// SmartCue bench prototype (B196): Seeed XIAO ESP32S3, LSM6DSO32 on SPI, two DRV2605L with coin
// LRAs (rear on Wire, front on Wire1), two FSR strips under the grip. See ../README.md.
//
// Core 1, imu_task: drains the IMU FIFO, stores raw samples in a PSRAM ring, runs the tracker and
// queues its events. loop(): events to haptics and BLE, detect() after the shot, haptic player at
// 5 ms steps, grip buzz, stroke upload, settings.
#include <Arduino.h>
#include <SPI.h>
#include <Wire.h>
#include <Preferences.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include "params.h"
#include "detector.h"
#include "tracker.h"

using namespace params;

// Pins
static const int PIN_CS = D3;
static const int PIN_SDA_REAR = D4, PIN_SCL_REAR = D5;
static const int PIN_SDA_FRONT = D6, PIN_SCL_FRONT = D7;
static const int PIN_FSR[2] = {D0, D1};

// IMU mounting: index of the IMU axis (0 x, 1 y, 2 z) and sign for each cue axis
static const int AX_AXIS = 0, AX_SIGN = +1;     // axial, + towards the tip
static const int UP_AXIS = 2, UP_SIGN = +1;     // up
static const int YAW_AXIS = 2, YAW_SIGN = +1;   // yaw rate about the up axis
static const int PITCH_AXIS = 1, PITCH_SIGN = +1;   // pitch rate, + raising the butt

// LSM6DSO32
static const uint8_t WHO_AM_I = 0x0F, FIFO_CTRL3 = 0x09, FIFO_CTRL4 = 0x0A, CTRL1_XL = 0x10,
                     CTRL2_G = 0x11, CTRL3_C = 0x12, FIFO_STATUS1 = 0x3A, FIFO_TAG = 0x78;
static const float ACC_LSB = 0.976e-3f * G;     // m/s^2 per LSB at +-32 g
static const float GYR_LSB = 0.070f;            // deg/s per LSB at 2000 dps
static SPISettings imu_spi(10000000, MSBFIRST, SPI_MODE3);

// DRV2605L
static const uint8_t DRV_ADDR = 0x5A, DRV_STATUS = 0x00, DRV_MODE = 0x01, DRV_RTP = 0x02,
                     DRV_LIBRARY = 0x03, DRV_GO = 0x0C, DRV_RATED = 0x16, DRV_CLAMP = 0x17,
                     DRV_FEEDBACK = 0x1A, DRV_CONTROL1 = 0x1B, DRV_CONTROL3 = 0x1D;
static const uint8_t LRA_RATED = 0x53;          // 2.0 V rms at 170 Hz, closed loop
static const uint8_t LRA_CLAMP = 0x89;          // about 3.0 V peak
static const uint8_t LRA_DRIVE_TIME = 24;       // 0.1 ms units: half period at 170 Hz less 0.5 ms
static TwoWire* const bus[2] = {&Wire, &Wire1}; // rear, front

// Ring of raw samples: ax, ay, az, gx, gy, gz (int16)
static const uint32_t RING = 20 * 3330;         // 20 s
static int16_t (*ring)[6];
static volatile uint32_t n_samples = 0;         // samples written since boot

// Last stroke window, raw, for upload
static const uint32_t WIN_MAX = RING;
static int16_t (*win)[6];
static uint32_t win_n = 0, win_id = 0, win_sent = 0;
static float *f_ax, *f_up, *f_yaw, *f_pitch, *f_work;
static StrokeResult last;

struct Event { TrackEvent ev; uint32_t a, z; };
static QueueHandle_t events;
static Tracker tracker;

// Settings, kept in NVS
struct Settings { int level = 3; float pause = 0.30f; float relaxed = 0, tight = 0; bool silent = false; };
static Settings cfg;
static Preferences prefs;

// Haptic player: a queue of patterns with start times
struct Play { int pattern; uint32_t t0; };
static Play plays[4];
static int n_plays = 0;
static uint32_t next_step = 0;
static float grip = 0;                          // grip buzz amplitude
static float fsr_mv = 0;                        // smoothed sum of both strips

// BLE
static const char* SVC_UUID = "5c0e0001-6a1e-4b8e-9d3c-2f5a6b7c8d90";
static const char* EVT_UUID = "5c0e0002-6a1e-4b8e-9d3c-2f5a6b7c8d90";   // notify: text lines
static const char* WIN_UUID = "5c0e0003-6a1e-4b8e-9d3c-2f5a6b7c8d90";   // notify: window chunks
static const char* CMD_UUID = "5c0e0004-6a1e-4b8e-9d3c-2f5a6b7c8d90";   // write: commands
static BLECharacteristic *c_evt, *c_win, *c_cmd;
static volatile bool connected = false;
static const int CHUNK = 240;                   // bytes of window data per notify, after the offset

// ---------- IMU ----------
static void imu_write(uint8_t reg, uint8_t val) {
    SPI.beginTransaction(imu_spi);
    digitalWrite(PIN_CS, LOW);
    SPI.transfer(reg);
    SPI.transfer(val);
    digitalWrite(PIN_CS, HIGH);
    SPI.endTransaction();
}

static void imu_read(uint8_t reg, uint8_t* buf, int n) {
    SPI.beginTransaction(imu_spi);
    digitalWrite(PIN_CS, LOW);
    SPI.transfer(reg | 0x80);
    for (int k = 0; k < n; k++) buf[k] = SPI.transfer(0);
    digitalWrite(PIN_CS, HIGH);
    SPI.endTransaction();
}

static bool imu_begin() {
    pinMode(PIN_CS, OUTPUT);
    digitalWrite(PIN_CS, HIGH);
    SPI.begin();
    uint8_t id = 0;
    imu_read(WHO_AM_I, &id, 1);
    if (0x6C != id) return false;
    imu_write(CTRL3_C, 0x01);                   // software reset
    delay(20);
    imu_write(CTRL3_C, 0x44);                   // block data update, address increment
    imu_write(CTRL1_XL, 0x94);                  // 3.33 kHz, +-32 g
    imu_write(CTRL2_G, 0x9C);                   // 3.33 kHz, 2000 dps
    imu_write(FIFO_CTRL3, 0x99);                // FIFO: accel and gyro at 3.33 kHz
    imu_write(FIFO_CTRL4, 0x06);                // FIFO continuous
    return true;
}

static void imu_task(void*) {
    int16_t acc[3] = {}, gyr[3] = {};
    bool have_a = false, have_g = false;
    for (;;) {
        uint8_t st[2];
        imu_read(FIFO_STATUS1, st, 2);
        int words = st[0] | ((st[1] & 0x03) << 8);
        while (words-- > 0) {
            uint8_t w[7];
            imu_read(FIFO_TAG, w, 7);
            const int tag = w[0] >> 3;
            int16_t* d = 0x01 == tag ? gyr : 0x02 == tag ? acc : nullptr;
            if (!d) continue;
            for (int k = 0; k < 3; k++) d[k] = (int16_t)(w[1 + 2 * k] | (w[2 + 2 * k] << 8));
            if (0x01 == tag) have_g = true; else have_a = true;
            if (!(have_a && have_g)) continue;
            have_a = have_g = false;
            int16_t* r = ring[n_samples % RING];
            for (int k = 0; k < 3; k++) { r[k] = acc[k]; r[3 + k] = gyr[k]; }
            n_samples = n_samples + 1;
            const float ax = AX_SIGN * acc[AX_AXIS] * ACC_LSB;
            const float up = UP_SIGN * acc[UP_AXIS] * ACC_LSB;
            const float yaw = YAW_SIGN * gyr[YAW_AXIS] * GYR_LSB;
            const float pitch = PITCH_SIGN * gyr[PITCH_AXIS] * GYR_LSB;
            const TrackEvent ev = tracker.push(ax, up, yaw, pitch);
            if (EV_NONE != ev) {
                Event e = {ev, tracker.addr_start, tracker.win_end};
                xQueueSend(events, &e, 0);
            }
        }
        vTaskDelay(pdMS_TO_TICKS(5));           // FIFO holds about 65 ms of both sensors
    }
}

// ---------- Haptics ----------
static void drv_write(int side, uint8_t reg, uint8_t val) {
    bus[side]->beginTransmission(DRV_ADDR);
    bus[side]->write(reg);
    bus[side]->write(val);
    bus[side]->endTransmission();
}

static uint8_t drv_read(int side, uint8_t reg) {
    bus[side]->beginTransmission(DRV_ADDR);
    bus[side]->write(reg);
    bus[side]->endTransmission(false);
    bus[side]->requestFrom(DRV_ADDR, (uint8_t)1);
    return bus[side]->available() ? bus[side]->read() : 0xFF;
}

static bool drv_begin(int side) {
    drv_write(side, DRV_MODE, 0x00);            // out of standby
    drv_write(side, DRV_FEEDBACK, 0xB6);        // LRA, brake 3, loop gain 2, back-EMF gain 2
    drv_write(side, DRV_RATED, LRA_RATED);
    drv_write(side, DRV_CLAMP, LRA_CLAMP);
    drv_write(side, DRV_CONTROL1, 0x80 | LRA_DRIVE_TIME);
    drv_write(side, DRV_MODE, 0x07);            // auto-calibration
    drv_write(side, DRV_GO, 0x01);
    const uint32_t t0 = millis();
    while ((drv_read(side, DRV_GO) & 0x01) && millis() - t0 < 1500) delay(10);
    const bool ok = 0 == (drv_read(side, DRV_STATUS) & 0x08);
    drv_write(side, DRV_LIBRARY, 0x06);         // LRA library
    drv_write(side, DRV_CONTROL3, 0xA8);        // RTP data unsigned
    drv_write(side, DRV_MODE, 0x05);            // real-time playback
    drv_write(side, DRV_RTP, 0);
    return ok;
}

static int find_pattern(const char* name) {
    for (int k = 0; k < N_PATTERNS; k++)
        if (0 == strcmp(PATTERNS[k].name, name)) return k;
    return -1;
}

static void play(const char* name, uint32_t delay_ms = 0) {
    const int k = find_pattern(name);
    if (k < 0 || n_plays >= 4) return;
    plays[n_plays++] = {k, millis() + delay_ms};
}

static void stop_all() { n_plays = 0; }

static uint32_t pattern_ms(int k) { return PATTERNS[k].n * STEP_MS; }

// One 5 ms step: the running pattern, else the grip buzz, else off
static void haptic_step() {
    const uint32_t now = millis();
    if ((int32_t)(now - next_step) < 0) return;
    next_step = now + STEP_MS;
    uint8_t out[2] = {0, 0};
    bool busy = false;
    while (n_plays > 0 && (int32_t)(now - plays[0].t0) >= (int32_t)pattern_ms(plays[0].pattern)) {
        for (int j = 1; j < n_plays; j++) plays[j - 1] = plays[j];
        n_plays--;
    }
    if (n_plays > 0 && (int32_t)(now - plays[0].t0) >= 0) {
        const Pattern& p = PATTERNS[plays[0].pattern];
        const int s = (now - plays[0].t0) / STEP_MS;
        out[0] = p.rear[s];
        out[1] = p.front[s];
        busy = true;
    }
    if (!busy && grip > 0) out[0] = out[1] = (uint8_t)(grip * 255);
    if (cfg.silent) out[0] = out[1] = 0;
    drv_write(0, DRV_RTP, out[0]);
    drv_write(1, DRV_RTP, out[1]);
}

// Grip pressure: share p between the relaxed (0) and tight (1) hold, as make_haptics.grip_amp
static void grip_update() {
    static uint32_t t_last = 0;
    if (millis() - t_last < 20) return;
    t_last = millis();
    const float mv = analogReadMilliVolts(PIN_FSR[0]) + analogReadMilliVolts(PIN_FSR[1]);
    fsr_mv += 0.2f * (mv - fsr_mv);
    const int st = tracker.state();             // 0 idle .. 3 ready: before the backswing
    if (cfg.tight <= cfg.relaxed || st > 3) { grip = 0; return; }
    const float p = (fsr_mv - cfg.relaxed) / (cfg.tight - cfg.relaxed);
    const float a = GRIP_AMP * fminf(1.0f, fmaxf(0.0f, p));
    grip = a >= AMP_MIN ? a : 0.0f;
}

// ---------- BLE ----------
static void send_line(const char* fmt, ...) {
    char buf[200];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    Serial.println(buf);
    if (!connected) return;
    c_evt->setValue((uint8_t*)buf, strlen(buf));
    c_evt->notify();
}

static void save_settings() {
    prefs.putInt("level", cfg.level);
    prefs.putFloat("pause", cfg.pause);
    prefs.putFloat("relaxed", cfg.relaxed);
    prefs.putFloat("tight", cfg.tight);
    prefs.putBool("silent", cfg.silent);
}

static void send_settings() {
    send_line("settings level=%d pause=%.2f relaxed=%.0f tight=%.0f mode=%s", cfg.level, cfg.pause,
              cfg.relaxed, cfg.tight, cfg.silent ? "silent" : "learn");
}

// Commands: level N | pause S | teach relaxed | teach tight | mode learn|silent | play NAME |
//           send | settings
static void command(const String& s) {
    if (s.startsWith("level ")) {
        const int n = s.substring(6).toInt();
        if (n >= 1 && n <= N_LEVELS) cfg.level = n;
    } else if (s.startsWith("pause ")) {
        const float t = s.substring(6).toFloat();
        if (t >= 0.2f && t <= 1.0f) cfg.pause = t;
    } else if (s == "teach relaxed") {
        cfg.relaxed = fsr_mv;
    } else if (s == "teach tight") {
        cfg.tight = fsr_mv;
    } else if (s == "mode learn" || s == "mode silent") {
        cfg.silent = s == "mode silent";
    } else if (s.startsWith("play ")) {
        play(s.substring(5).c_str());
        send_line("played %s", s.substring(5).c_str());
        return;
    } else if (s == "send") {
        win_sent = 0;
        return;
    } else if (s != "settings") {
        send_line("unknown %s", s.c_str());
        return;
    }
    tracker.set.level = cfg.level;
    tracker.set.deliver_pause = cfg.pause;
    save_settings();
    send_settings();
}

static String pending_cmd;
static volatile bool cmd_ready = false;

class CmdCallbacks : public BLECharacteristicCallbacks {
    void onWrite(BLECharacteristic* c) override {
        pending_cmd = String(c->getValue().c_str());
        pending_cmd.trim();
        cmd_ready = true;
    }
};

class ServerCallbacks : public BLEServerCallbacks {
    void onConnect(BLEServer*) override { connected = true; }
    void onDisconnect(BLEServer* s) override {
        connected = false;
        s->getAdvertising()->start();
    }
};

static void ble_begin() {
    BLEDevice::init("SmartCue");
    BLEDevice::setMTU(247);
    BLEServer* server = BLEDevice::createServer();
    server->setCallbacks(new ServerCallbacks());
    BLEService* svc = server->createService(SVC_UUID);
    c_evt = svc->createCharacteristic(EVT_UUID, BLECharacteristic::PROPERTY_NOTIFY);
    c_evt->addDescriptor(new BLE2902());
    c_win = svc->createCharacteristic(WIN_UUID, BLECharacteristic::PROPERTY_NOTIFY);
    c_win->addDescriptor(new BLE2902());
    c_cmd = svc->createCharacteristic(CMD_UUID, BLECharacteristic::PROPERTY_WRITE);
    c_cmd->setCallbacks(new CmdCallbacks());
    svc->start();
    BLEAdvertising* adv = BLEDevice::getAdvertising();
    adv->addServiceUUID(SVC_UUID);
    adv->start();
}

// Window upload: chunks of uint32 byte offset + up to CHUNK bytes, a few per loop
static void upload_step() {
    const uint32_t bytes = win_n * sizeof(win[0]);
    if (!connected || win_sent >= bytes) return;
    for (int k = 0; k < 4 && win_sent < bytes; k++) {
        uint8_t buf[4 + CHUNK];
        const uint32_t n = min((uint32_t)CHUNK, bytes - win_sent);
        memcpy(buf, &win_sent, 4);
        memcpy(buf + 4, (uint8_t*)win + win_sent, n);
        c_win->setValue(buf, 4 + n);
        c_win->notify();
        win_sent += n;
    }
    if (win_sent >= bytes) send_line("sent %lu", (unsigned long)win_id);
}

// ---------- Stroke ----------
static void after_shot(uint32_t a, uint32_t z) {
    const uint32_t n = z - a;
    if (n > WIN_MAX || n_samples - a > RING) {
        send_line("window lost n=%lu", (unsigned long)n);
        return;
    }
    for (uint32_t k = 0; k < n; k++) {
        const int16_t* r = ring[(a + k) % RING];
        memcpy(win[k], r, sizeof(win[0]));
        f_ax[k] = AX_SIGN * r[AX_AXIS] * ACC_LSB;
        f_up[k] = UP_SIGN * r[UP_AXIS] * ACC_LSB;
        f_yaw[k] = YAW_SIGN * r[3 + YAW_AXIS] * GYR_LSB;
        f_pitch[k] = PITCH_SIGN * r[3 + PITCH_AXIS] * GYR_LSB;
    }
    win_n = n;
    win_id++;
    last = detect(f_ax, f_up, f_yaw, f_pitch, n, cfg.level, f_work);
    if (!last.ok) {
        send_line("result id=%lu none", (unsigned long)win_id);   // no impact, or a tap
    } else {
        if (F_SHORT_FOLLOW != last.top)         // short follow has no pattern
            play(fault_name(last.top));
        const uint32_t gap = F_SHORT_FOLLOW != last.top
            ? pattern_ms(find_pattern(fault_name(last.top))) + AFTER_GAP_MS : 0;
        play(PACE_RIGHT == last.pace ? "pace right" : PACE_HARD == last.pace ? "pace hard"
                                                                              : "pace soft", gap);
        send_line("result id=%lu top=%s faults=%u pace=%s v=%.3f pause=%.3f follow=%.3f "
                  "pitch=%.2f yaw=%.3f impact=%d", (unsigned long)win_id, fault_name(last.top),
                  last.faults, pace_name(last.pace), last.v, last.pause, last.follow, last.pitch,
                  last.yaw, last.i_impact);
    }
    send_line("stroke id=%lu n=%lu fs=%.0f level=%d acc_lsb=%.6g gyr_lsb=%.6g", (unsigned long)win_id,
              (unsigned long)n, FS, cfg.level, ACC_LSB, GYR_LSB);
    win_sent = 0;
}

static void handle(const Event& e) {
    switch (e.ev) {
    case EV_ADDRESS: {
        char name[20];
        snprintf(name, sizeof name, "pace rhythm %d", cfg.level);
        play(name);
        send_line("address");
        break;
    }
    case EV_READY: play("ready"); send_line("ready"); break;
    case EV_DELIVER: play("deliver"); send_line("deliver"); break;
    case EV_IMPACT: stop_all(); send_line("impact"); break;
    case EV_DONE: after_shot(e.a, e.z); break;
    case EV_ABORT: stop_all(); send_line("abort"); break;
    default: break;
    }
}

void setup() {
    Serial.begin(115200);
    prefs.begin("smartcue", false);
    cfg.level = prefs.getInt("level", cfg.level);
    cfg.pause = prefs.getFloat("pause", cfg.pause);
    cfg.relaxed = prefs.getFloat("relaxed", 0);
    cfg.tight = prefs.getFloat("tight", 0);
    cfg.silent = prefs.getBool("silent", false);
    tracker.reset();
    tracker.set.level = cfg.level;
    tracker.set.deliver_pause = cfg.pause;
    ring = (int16_t(*)[6])ps_malloc(RING * sizeof(ring[0]));
    win = (int16_t(*)[6])ps_malloc(WIN_MAX * sizeof(win[0]));
    f_ax = (float*)ps_malloc(WIN_MAX * sizeof(float));
    f_up = (float*)ps_malloc(WIN_MAX * sizeof(float));
    f_yaw = (float*)ps_malloc(WIN_MAX * sizeof(float));
    f_pitch = (float*)ps_malloc(WIN_MAX * sizeof(float));
    f_work = (float*)ps_malloc(2 * WIN_MAX * sizeof(float));
    if (!ring || !win || !f_ax || !f_up || !f_yaw || !f_pitch || !f_work) {
        Serial.println("PSRAM: allocation failed (enable OPI PSRAM)");
        for (;;) delay(1000);
    }
    Wire.begin(PIN_SDA_REAR, PIN_SCL_REAR, 400000);
    Wire1.begin(PIN_SDA_FRONT, PIN_SCL_FRONT, 400000);
    Serial.printf("DRV rear %s, front %s\n", drv_begin(0) ? "ok" : "calibration failed",
                  drv_begin(1) ? "ok" : "calibration failed");
    if (!imu_begin()) {
        Serial.println("IMU: no LSM6DSO32");
        for (;;) delay(1000);
    }
    analogReadResolution(12);
    ble_begin();
    events = xQueueCreate(16, sizeof(Event));
    xTaskCreatePinnedToCore(imu_task, "imu", 4096, nullptr, 5, nullptr, 1);
    send_settings();
}

void loop() {
    Event e;
    while (xQueueReceive(events, &e, 0)) handle(e);
    if (cmd_ready) { cmd_ready = false; command(pending_cmd); }
    grip_update();
    haptic_step();
    upload_step();
    delay(1);
}
