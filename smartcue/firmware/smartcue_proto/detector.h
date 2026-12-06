// Stroke analysis after the shot: the phase detector of tools/make_stroke.py, in plain C++.
// Input: one stroke window from the start of address to rest, at params::FS, in the cue's frame:
// axial specific force (m/s^2, + towards the tip), up specific force (m/s^2), yaw rate and pitch
// rate (deg/s, pitch + raising the butt).
#pragma once

enum Fault { F_GOOD = 0, F_WOBBLE, F_NO_PAUSE, F_DECELERATE, F_RAISED, F_SHORT_FOLLOW, N_FAULTS };
enum Pace { PACE_SOFT = 0, PACE_RIGHT, PACE_HARD };

struct StrokeResult {
    bool ok;                        // false: no impact in the window, or a tap (cue at rest)
    int top;                        // Fault with the highest priority, F_GOOD if none
    unsigned faults;                // bit per Fault
    int pace;                       // Pace
    float v;                        // m/s cue speed at impact
    float pause;                    // s
    float follow;                   // m
    float pitch;                    // deg, cue elevation at address (butt raised)
    float yaw;                      // deg, largest yaw off the feathering line in the delivery
    int i_impact;                   // sample index of the impact in the window
};

const char* fault_name(int f);
const char* pace_name(int p);

// work: scratch buffer of at least 2 n floats (PSRAM on the board)
StrokeResult detect(const float* ax, const float* up, const float* yaw_rate,
                    const float* pitch_rate, int n, int level, float* work);
