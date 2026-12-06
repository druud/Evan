// Host test of tracker and detector: reads strokes written by tools/check_firmware.py
// (per stroke: int32 level, int32 n, then n x 4 float32: axial, up, yaw rate, pitch rate), runs the tracker
// sample by sample and the detector on the tracker's window, prints one line per stroke.
#include "../smartcue_proto/detector.h"
#include "../smartcue_proto/tracker.h"
#include <stdio.h>
#include <stdint.h>
#include <vector>

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: host_test strokes.bin\n"); return 2; }
    FILE* f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    int32_t hdr[2];
    while (2 == fread(hdr, sizeof(int32_t), 2, f)) {
        const int level = hdr[0], n = hdr[1];
        std::vector<float> raw(4 * (size_t)n), ax(n), up(n), yaw(n), gp(n), work(2 * (size_t)n);
        if ((size_t)(4 * n) != fread(raw.data(), sizeof(float), 4 * (size_t)n, f)) return 3;
        for (int k = 0; k < n; k++) {
            ax[k] = raw[4 * k]; up[k] = raw[4 * k + 1]; yaw[k] = raw[4 * k + 2]; gp[k] = raw[4 * k + 3];
        }
        Tracker t;
        t.reset();
        t.set.level = level;
        int i_addr = -1, i_ready = -1, i_deliver = -1, i_impact = -1, i_done = -1;
        for (int k = 0; k < n; k++) {
            switch (t.push(ax[k], up[k], yaw[k], gp[k])) {
            case EV_ADDRESS: if (i_addr < 0) i_addr = k; break;
            case EV_READY: if (i_ready < 0) i_ready = k; break;
            case EV_DELIVER: if (i_deliver < 0) i_deliver = k; break;
            case EV_IMPACT: if (i_impact < 0) i_impact = k; break;
            case EV_DONE: if (i_done < 0) i_done = k; break;
            default: break;
            }
            if (i_done >= 0) break;
        }
        int a = (int)t.addr_start, z = i_done >= 0 ? (int)t.win_end : n;
        StrokeResult w = detect(&ax[a], &up[a], &yaw[a], &gp[a], z - a, level, work.data());
        printf("%d %d %d %d %d %d %d %d | %d %d %d %.5f %.4f %.5f %.3f %.4f\n", level, i_addr,
               i_ready, i_deliver, i_impact, i_done, a, z, (int)w.ok, w.top, w.pace, w.v, w.pause,
               w.follow, w.pitch, w.yaw);
    }
    return 0;
}
