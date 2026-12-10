#pragma bank 255

#include <gb/gb.h>
#include "maple_audio.h"
#include "music_manager.h"
#include "states/maple.h"

/* "Porchlight Rag" — eight bars of D major, with an off-beat second pulse,
 * a wave-channel walking bass and brushed noise drums. One cell is a
 * sixteenth note. H sustains the envelope; R articulates a rest. */
enum {
    R, H, C2, CS2, D2, DS2, E2, F2, FS2, G2, GS2, A2, AS2, B2,
    C3, CS3, D3, DS3, E3, F3, FS3, G3, GS3, A3, AS3, B3,
    C4, CS4, D4, DS4, E4, F4, FS4, G4, GS4, A4, AS4, B4,
    C5, CS5, D5, DS5, E5, F5, FS5, G5, GS5, A5, AS5, B5,
    C6, CS6, D6, DS6, E6, F6, FS6, G6, GS6, A6, AS6, B6
};

static const uint16_t pulse_pitch[] = {
       0,    0,   44,  157,  263,  363,  457,  547,  631,  711,  786,  856,  923,  986,
    1046, 1102, 1155, 1205, 1253, 1297, 1339, 1379, 1417, 1452, 1486, 1517,
    1547, 1575, 1602, 1627, 1650, 1673, 1694, 1714, 1732, 1750, 1767, 1783,
    1798, 1812, 1825, 1837, 1849, 1860, 1871, 1881, 1890, 1899, 1907, 1915,
    1923, 1930, 1936, 1943, 1949, 1954, 1959, 1964, 1969, 1974, 1978, 1982
};

static const uint8_t lead[8][16] = {
    { R, A4, D5, H, FS5, H, E5, R, D5, H, A4, H, B4, R, A4, H },
    { FS4, H, B4, R, D5, H, FS5, H, E5, D5, B4, H, H, R, D5, H },
    { B4, H, D5, H, G5, R, FS5, E5, D5, H, B4, R, A4, B4, D5, H },
    { E5, H, CS5, A4, G4, H, A4, H, R, A4, CS5, E5, H, R, A4, H },
    { D5, H, FS5, H, A5, H, H, R, FS5, E5, D5, H, E5, R, FS5, H },
    { G5, H, D5, B4, G4, H, B4, R, D5, H, E5, FS5, G5, H, E5, R },
    { B4, D5, E5, H, G5, E5, D5, H, CS5, H, A4, G4, E4, R, A4, CS5 },
    { D5, H, FS5, R, E5, D5, A4, H, D5, H, H, H, R, R, E4, FS4 }
};
/* Eight eighth-note bass slots per bar. Brief gaps after long notes leave 
 * room for the next plucked attack. */
static const uint8_t bass[8][8] = {
    {D2,H,A2,D3,FS2,H,A2,AS2}, {B2,H,FS2,A2,B2,D3,FS2,A2},
    {G2,H,D3,B2,G2,H,A2,B2},   {A2,H,E3,G2,A2,E3,CS3,E2},
    {FS2,H,A2,D3,FS2,E2,FS2,A2}, {G2,D3,B2,A2,G2,H,D3,CS3},
    {E2,H,G2,B2,A2,H,CS3,E3}, {D2,FS2,A2,D3,D2,H,R,A2}
};
static const uint8_t chord[8][4] = {
    {FS4,A4,B4,D5}, {FS4,A4,B4,D5}, {B4,D5,E5,G5}, {CS5,E5,G5,A4},
    {A4,D5,FS5,B4}, {G4,B4,D5,E5}, {G4,B4,CS5,G4}, {FS4,A4,D5,B4}
};

/* "Last Call at the Palms": an F-major tune with a pickup on the
 * last sixteenth and a syncopated bass under the off-beat chords. */
static const uint8_t palms_lead[4][16] = {
    {A4,H,R,C5, H,A4,G4,R, F4,H,A4,C5, H,H,R,D5},
    {F5,H,E5,C5, H,A4,R,G4, AS4,H,D5,H, C5,AS4,R,A4},
    {G4,H,AS4,D5, H,R,F5,H, E5,C5,H,AS4, G4,H,R,E4},
    {F4,A4,C5,H, D5,C5,A4,R, F4,H,H,R, R,R,G4,A4}
};
static const uint8_t palms_bass[4][8] = {
    {F2,H,C3,R,F3,H,C3,E2}, {AS2,H,F3,R,D3,H,F2,A2},
    {G2,H,D3,R,C3,H,G2,E2}, {F2,H,C3,R,F3,C3,H,G2}
};
static const uint8_t palms_chord[4][4] = {
    {A4,C5,E5,C5}, {D4,F4,A4,F4}, {AS4,D5,E5,AS4}, {A4,C5,D5,C5}
};

/* "Porch Lights": a B-minor call and answer. Long notes give the short
 * echoes and the quieter drum part room between delivery sounds. */
static const uint8_t blue_lead[4][16] = {
    {R,R,FS4,H, B4,H,H,R, D5,H,CS5,H, B4,H,R,FS4},
    {G4,H,H,R, B4,H,D5,H, A4,H,H,R, FS4,H,R,A4},
    {E4,H,G4,H, B4,H,R,D5, E5,H,H,R, D5,B4,H,R},
    {CS5,H,A4,H, FS4,H,R,CS5, B4,H,H,H, R,R,D4,FS4}
};
static const uint8_t blue_bass[4][8] = {
    {B2,H,FS2,H,B2,H,D3,H}, {G2,H,D3,H,A2,H,E3,H},
    {E2,H,B2,H,G2,H,E3,H}, {FS2,H,CS3,H,B2,H,FS2,H}
};
static const uint8_t blue_chord[4][4] = {
    {D4,FS4,A4,FS4}, {B3,D4,CS4,E4}, {G4,B4,D5,B4}, {AS3,CS4,D4,FS4}
};

typedef struct {
    const uint8_t (*melody)[16];
    const uint8_t (*bassline)[8];
    const uint8_t (*harmony)[4];
    uint8_t bar_mask, lead_duty, beat_envelope, tempo_offset;
} route_tune_t;

static const route_tune_t tunes[] = {
    {lead, bass, chord, 7, 0x80, 0x51, 0},
    {palms_lead, palms_bass, palms_chord, 3, 0x40, 0x51, 0},
    {blue_lead, blue_bass, blue_chord, 3, 0x80, 0x31, 1}
};
static const route_tune_t *tune;
/* An asymmetric 32-sample bass cycle, with a rounded start and a little
 * shoulder on the descent. Written with CH3's DAC disabled. */
static const uint8_t bass_wave[16] = {
    0x89,0xbd,0xef,0xfe,0xdc,0xba,0xa9,0x98,
    0x76,0x54,0x32,0x10,0x01,0x23,0x45,0x67
};

typedef struct {
    uint8_t frames;
    uint8_t note;
    uint8_t envelope;
    uint8_t noise;
} cue_step_t;

/* Noise values select three different one-shot transients on CH4. */
enum { QUIET, FLICK, CLICK, THUD, RATTLE, TAP };
static const cue_step_t throw_cue[] = {
    {2,D6,0x61,FLICK}, {3,A5,0x41,QUIET}, {0,0,0,0}
};
static const cue_step_t deliver_cue[] = {
    {4,D5,0xa2,CLICK}, {4,FS5,0x92,QUIET}, {6,A5,0xa2,QUIET},
    {14,D6,0xa2,QUIET}, {0,0,0,0}
};
/* A soft knock followed by a two-note answer on the porch. The mailbox
 * keeps its higher, four-note bell. Off-target rolls make one dry tap. */
static const cue_step_t porch_cue[] = {
    {2,R,0,TAP}, {5,D4,0x83,QUIET}, {10,A4,0x72,QUIET}, {0,0,0,0}
};
static const cue_step_t land_cue[] = {
    {3,R,0,TAP}, {0,0,0,0}
};
static const cue_step_t crash_cue[] = {
    {4,E3,0x91,THUD}, {4,B2,0x71,RATTLE}, {5,G2,0x71,THUD},
    {9,D2,0x71,QUIET}, {0,0,0,0}
};
static const cue_step_t bundle_cue[] = {
    {3,A4,0x82,CLICK}, {3,E5,0x82,QUIET}, {3,A4,0x62,FLICK},
    {7,B5,0x81,QUIET}, {0,0,0,0}
};
static const cue_step_t miss_cue[] = {
    {5,E4,0x72,CLICK}, {7,CS4,0x61,QUIET}, {0,0,0,0}
};
static const cue_step_t damage_cue[] = {
    {3,CS5,0x92,RATTLE}, {4,C5,0x72,RATTLE}, {6,FS4,0x72,CLICK},
    {7,C4,0x71,QUIET}, {0,0,0,0}
};
static const cue_step_t finish_cue[] = {
    {6,A4,0xa3,CLICK}, {6,D5,0xa3,QUIET}, {6,FS5,0xa3,QUIET},
    {3,R,0,QUIET}, {7,A5,0xb3,QUIET}, {5,G5,0x82,QUIET},
    {6,FS5,0x92,QUIET}, {18,D6,0xb3,CLICK}, {0,0,0,0}
};
static const cue_step_t over_cue[] = {
    {8,A4,0x83,THUD}, {8,G4,0x83,QUIET}, {8,F4,0x83,QUIET},
    {5,E4,0x73,QUIET}, {18,D4,0x92,QUIET}, {0,0,0,0}
};
static const cue_step_t * const cues[MAPLE_FX_COUNT] = {
    throw_cue, deliver_cue, crash_cue, bundle_cue,
    miss_cue, finish_cue, damage_cue, over_cue, porch_cue, land_cue
};
static const uint8_t priority[MAPLE_FX_COUNT] = {1,4,5,3,2,6,4,6,4,1};

static uint8_t running, coda, bar, row, row_time;
static uint8_t cue_time, cue_priority;
static const cue_step_t *cue;

static void play_lead(uint8_t note) {
    if (note == H) return;
    if (note == R) { NR12_REG = 0; return; }
    uint16_t pitch = pulse_pitch[note];
    NR11_REG = tune->lead_duty;
    NR12_REG = (row & 3u) ? 0x73 : 0x93;
    NR13_REG = (uint8_t)pitch;
    NR14_REG = 0x80u | (uint8_t)(pitch >> 8);
}

static void play_second(uint8_t note, uint8_t env, uint8_t duty) {
    if (note == R) { NR22_REG = 0; return; }
    uint16_t pitch = pulse_pitch[note];
    NR21_REG = duty;
    NR22_REG = env;
    NR23_REG = (uint8_t)pitch;
    NR24_REG = 0x80u | (uint8_t)(pitch >> 8);
}

static void play_bass(uint8_t note) {
    if (note == H) return;
    if (note == R) { NR32_REG = 0; return; }
    /* Wave pitch uses half the pulse clock and hence the next octave's value. */
    uint16_t pitch = pulse_pitch[note + 12u];
    NR32_REG = 0x40;
    NR33_REG = (uint8_t)pitch;
    NR34_REG = 0x80u | (uint8_t)(pitch >> 8);
}

static void noise(uint8_t envelope, uint8_t polynomial) {
    NR42_REG = envelope;
    NR43_REG = polynomial;
    NR44_REG = 0x80;
}

static void play_row(void) {
    play_lead(tune->melody[bar][row]);
    if (!(row & 1u)) play_bass(tune->bassline[bar][row >> 1]);
    if (cue) return; /* CH2 and CH4 belong to the cue for its full duration. */
    if ((row & 3u) == 2u) {
        play_second(tune->harmony[bar][row >> 2], 0x51, 0x40);
    } else if (row == 4u || row == 12u) {
        noise(tune->beat_envelope, 0x33);
    } else if ((row & 3u) == 0u) {
        noise(0x42, 0x64);
    } else if (row == 7u || row == 15u) {
        noise(0x21, (bar & 1u) ? 0x08 : 0x12);
    }
}

static void cue_next(void) {
    const cue_step_t *step = cue;
    if (!step->frames) {
        cue = 0;
        cue_priority = 0;
        NR22_REG = 0;
        NR42_REG = 0;
        return;
    }
    play_second(step->note, step->envelope, 0x40);
    switch (step->noise) {
        case FLICK: noise(0x61, 0x24); break;
        case CLICK: noise(0x41, 0x09); break;
        case THUD: noise(0x92, 0x64); break;
        case RATTLE: noise(0x71, 0x35); break;
        case TAP: noise(0x41, 0x34); break;
    }
    cue_time = step->frames;
    ++cue;
}

void maple_audio_begin(void) BANKED {
    /* Both gates are inspected by GB Studio's timer ISR before it writes
     * audio registers. Scene scripts leave tracks and UI sounds idle here. */
    sfx_reset_sample();
    music_stop();
    sfx_sound_init();
    NR10_REG = 0;
    NR30_REG = 0;
    for (uint8_t i = 0; i < 16u; ++i) AUD3WAVE[i] = bass_wave[i];
    NR30_REG = 0x80;
    cue = 0;
    cue_time = cue_priority = coda = bar = row = row_time = 0;
    tune = &tunes[maple_route_index];
    running = 1;
}

void maple_audio_fx(uint8_t kind) BANKED {
    if (!running || kind >= MAPLE_FX_COUNT || priority[kind] < cue_priority) return;
    if (kind == MAPLE_FX_FINISH || kind == MAPLE_FX_OVER) {
        coda = 1;
        NR12_REG = 0;
        NR32_REG = 0;
    } else if (coda) {
        return;
    }
    cue = cues[kind];
    cue_priority = priority[kind];
    cue_next();
}

void maple_audio_tick(uint8_t pace) BANKED {
    if (!running) return;
    if (cue && !--cue_time) cue_next();
    if (coda) return;
    if (row_time) { --row_time; return; }
    play_row();
    /* Faster riding tightens the answering sixteenth without changing pitch. */
    uint8_t even_rows = pace == 0 ? 9u : 8u;
    uint8_t odd_rows = pace >= 2u ? 6u : 7u;
    row_time = ((row & 1u) ? odd_rows : even_rows) - 1u + tune->tempo_offset;
    if (++row == 16u) {
        row = 0;
        bar = (bar + 1u) & tune->bar_mask;
    }
}

void maple_audio_stop(void) BANKED {
    running = 0;
    cue = 0;
    cue_time = cue_priority = 0;
    sfx_sound_cut();
    NR30_REG = 0;
}
