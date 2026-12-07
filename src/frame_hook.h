/* FM1EXXL: drawing the firmware screens into MPC's own picture (newer MPC OS, the MPC 3 / Gen2), the way open-mpc's
 * draw-handler addin does on the MPC Sample. MPC there clears the spare overlay plane on its updates, so screens on a plane
 * flicker. Here nothing is taken from MPC: MPC's own calls that put a new picture on the display (atomic commit, page flip,
 * set plane) are caught inside MPC's process, and the screens are painted into that picture just before it is shown. While
 * MPC shows the same picture, a change of the screens is painted into the picture on the display.
 *
 * The catch: the "ioctl" entries of the libraries MPC loaded (libdrm, MPC itself) are pointed at fh_ioctl, which passes
 * every call on unchanged and only reads the display ones. This library stays loaded once the hook is in (RTLD_NODELETE),
 * so the hook never points at unloaded code. */
#pragma once
#include <stdint.h>

/* install the hook once per process; 0 on success */
int fh_install(void (*log)(const char *msg));
/* the display MPC uses: its DRM fd, the CRTC and the primary plane on it */
void fh_target(int fd, uint32_t crtc_id, uint32_t primary_plane);
/* the picture to paint (display coordinates, XRGB/ARGB 32-bit rows of w pixels), or px NULL for none. The pixels are copied.
 * check() runs on the picture about to be shown (its pixels through rgb()) and says whether our page is in it. */
typedef int (*fh_check_fn)(void *ctx, const uint8_t *map, uint32_t pitch, uint32_t w, uint32_t h, uint32_t fmt);
void fh_publish(const uint32_t *px, int x, int y, int w, int h, int blend, fh_check_fn check, void *ctx);
/* paint the current picture now (when the screens changed but MPC has not drawn a new picture) */
void fh_paint_current(void);
/* counters for the log */
void fh_stats(long *commits, long *painted);
