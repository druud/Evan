// Real-time phase tracker: follows a stroke sample by sample and raises the events for the
// signals between phases (ready, deliver) and the stroke window for detect().
// Works in blocks of BLOCK samples: a block is quiet when the axial and yaw signals barely vary
// and the mean axial acceleration (gravity taken out by the gyro pitch) is near zero; still when it and the block before are quiet and
// the speed integrated since the last still block is near zero.
#pragma once
#include <stdint.h>

// EV_ABORT: no progress for STATE_MAX in one state, back to idle without a window
enum TrackEvent { EV_NONE = 0, EV_ADDRESS, EV_READY, EV_DELIVER, EV_IMPACT, EV_DONE, EV_ABORT };

struct TrackerSettings {
    int level = 3;                  // pace level 1-5
    float deliver_pause = 0.30f;    // s of pause before the "deliver" tick
    float back_share = 0.8f;        // backswing counted long enough at this share of the level's
};

class Tracker {
public:
    TrackerSettings set;
    uint32_t addr_start = 0;        // sample index where the stroke window starts (address)
    uint32_t win_end = 0;           // sample index after the last sample of the window
    void reset();
    // One sample: axial and up specific force (m/s^2), yaw and pitch rate (deg/s). Returns an
    // event.
    TrackEvent push(float ax, float up, float yaw, float pitch_rate);
    int state() const { return st; }
private:
    enum { IDLE, ADDRESS, FEATHER, READY, BACK, PAUSE, DELIVERY, AFTER };
    int st = IDLE, last_st = IDLE;
    uint32_t i_state = 0;           // sample where the current state began
    uint32_t i = 0;                 // samples seen
    int nb = 0;                     // samples in the current block
    double s_ax = 0, s2_ax = 0, s_up = 0, s_yaw = 0, s2_yaw = 0, s_a = 0, s_gp = 0;
    int quiet_run = 0;              // quiet blocks in a row: low spread, mean at the offset
    double off_ax = 0, off_up = 0, off_yaw = 0, off_gp = 0;
    double th = 0, sin_th0 = 0;     // rad, pitch from the gyro since address
    double v = 0, x = 0, x_min = 0;
    uint32_t i_impact = 0;
    double hist_ax[8] = {}, hist_up[8] = {}, hist_yaw[8] = {}, hist_gp[8] = {};  // block means
    TrackEvent block_done(bool still);
};
