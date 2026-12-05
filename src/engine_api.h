/* FM1EXXL engine file interface (.fm1x): one FM-1 firmware, compiled natively for the Force, loaded with dlopen().
 * The engine file exports exactly one symbol, fm1x_engine(), returning this table. tools/make_engines.py writes
 * the engine side; src/fm1exxl.cc is the host side. Firmware calls go through call(inst, FN_xxx, args...),
 * numbered as below (the order of EXPORTS in make_engines.py). */
#pragma once
#include <stdint.h>

#define FM1X_ABI 1

enum {
    FN_INITIALIZE, FN_VERSION, FN_GET, FN_ALLOC, FN_FREE, FN_LAYOUT, FN_OPTIONS, FN_BOOT_OPTIONS, FN_INIT, FN_TICK,
    FN_FRAME, FN_IDLE, FN_AUDIO, FN_MIDI_IN, FN_MIDI_OUT_TAKE, FN_HALTED, FN_FLASH_STAGE, FN_FLASH, FN_FLASH_DIRTY,
    FN_FLASH_SYNC, FN_LABELS_EPOCH, FN_LABEL, FN_RACK_SYNC, FN_COUNT
};

typedef struct fm1x_api {
    int abi;                                              /* FM1X_ABI */
    const char *name;                                     /* display name, e.g. "GHOULBOX 2.4" */
    void *(*create)(void);                                /* a new firmware instance (NULL on failure) */
    void (*destroy)(void *inst);
    uint8_t *(*memory)(void *inst, uint32_t *size);       /* the firmware's memory (moves when it grows) */
    int (*call)(void *inst, int fn, int a, int b, int c, int d);
    int (*has)(int fn);                                   /* 1 when this firmware has that export */
    int (*dead)(void *inst);                              /* 1 after a firmware fault: the machine stays quiet */
} fm1x_api;

typedef const fm1x_api *(*fm1x_entry_fn)(void);
