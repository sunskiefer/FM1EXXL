/* FM1EXXL files: setups (.fm1s, all four machines), machine files (.fm1m, one machine) and the per-project memory file
 * (user/projects/<id>.fm1p). One format: "FM1X" + version + kind, a text part (settings, one per line) and for each machine
 * its firmware's own memory, run-length packed (flash images are mostly 0xFF). Saved by firmware name (the engine's file
 * name, its slug), never by position, so a setup keeps working when engines are added or moved. */
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <string>
#include <vector>

enum { FILE_SETUP = 1, FILE_MACHINE = 2, FILE_PROJECT = 3 };

struct MachineData {
    int index = -1;                 /* 0..3 = A..D */
    std::string slug;               /* engine file name without .fm1x; empty = no firmware */
    std::string path;               /* where it was loaded from (a hint; the slug decides) */
    int ch = 1;
    float lvl = 0.8f;
    float ql[7] = {0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f};
    float pan = 0.5f;                 /* MIXER (0.1.1): saved on an "x" line after the "m" line; older files leave the defaults */
    int mute = 0, solo = 0;
    std::vector<uint8_t> flash;     /* the firmware's own memory, may be empty */
};

struct SetupData {
    int kind = FILE_SETUP;
    int sel = 0;
    std::string name;
    MachineData m[4];
    int count = 0;                  /* machines present (a machine file has one) */
};

static void rle_pack(const std::vector<uint8_t> &in, std::vector<uint8_t> &out) {
    /* pairs: (count-1, byte) for runs of 3+, literals as (0x80|len-1, bytes...) with len <= 128; runs up to 128 */
    out.clear();
    size_t i = 0, n = in.size();
    while (i < n) {
        size_t r = 1;
        while (i + r < n && r < 128 && in[i + r] == in[i]) r++;
        if (r >= 3) { out.push_back((uint8_t)(r - 1)); out.push_back(in[i]); i += r; continue; }
        size_t s = i, l = 0;
        while (i < n && l < 128) {
            size_t rr = 1;
            while (i + rr < n && rr < 3 && in[i + rr] == in[i]) rr++;
            if (rr >= 3) break;
            i++; l++;
        }
        out.push_back((uint8_t)(0x80 | (l - 1)));
        out.insert(out.end(), in.begin() + (long)s, in.begin() + (long)(s + l));
    }
}
static bool rle_unpack(const uint8_t *p, size_t n, size_t raw, std::vector<uint8_t> &out) {
    out.clear();
    out.reserve(raw);
    size_t i = 0;
    while (i < n) {
        uint8_t c = p[i++];
        if (c & 0x80) {
            size_t l = (size_t)(c & 0x7f) + 1;
            if (i + l > n) return false;
            out.insert(out.end(), p + i, p + i + l);
            i += l;
        } else {
            if (i >= n) return false;
            out.insert(out.end(), (size_t)c + 1, p[i++]);
        }
        if (out.size() > raw) return false;
    }
    return out.size() == raw;
}

static void put32(std::vector<uint8_t> &b, uint32_t v) { for (int k = 0; k < 4; k++) b.push_back((uint8_t)(v >> (8 * k))); }
static bool get32(const uint8_t *p, size_t n, size_t &i, uint32_t &v) {
    if (i + 4 > n) return false;
    v = (uint32_t)p[i] | (uint32_t)p[i + 1] << 8 | (uint32_t)p[i + 2] << 16 | (uint32_t)p[i + 3] << 24;
    i += 4;
    return true;
}

static std::string setup_text(const SetupData &s) {
    std::string t = "name " + s.name + "\nsel " + std::to_string(s.sel) + "\n";
    char line[900];
    for (int k = 0; k < 4; k++) {
        const MachineData &m = s.m[k];
        if (m.index < 0) continue;
        snprintf(line, sizeof line, "m %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %s|%s\n", m.index, m.ch, m.lvl, m.ql[0], m.ql[1],
                 m.ql[2], m.ql[3], m.ql[4], m.ql[5], m.ql[6], m.slug.empty() ? "-" : m.slug.c_str(), m.path.c_str());
        t += line;
        snprintf(line, sizeof line, "x %d %.4f %d %d\n", m.index, m.pan, m.mute, m.solo);
        t += line;
    }
    return t;
}

static void setup_parse_text(SetupData &s, const char *t) {
    s.count = 0;
    for (int k = 0; k < 4; k++) s.m[k] = MachineData();
    const char *p = t;
    while (*p) {
        const char *e = strchr(p, '\n');
        std::string line(p, e ? (size_t)(e - p) : strlen(p));
        p = e ? e + 1 : p + line.size();
        if (line.compare(0, 5, "name ") == 0) s.name = line.substr(5);
        else if (line.compare(0, 4, "sel ") == 0) s.sel = atoi(line.c_str() + 4) & 3;
        else if (line.compare(0, 2, "x ") == 0) {
            int idx, mu, so;
            float pa;
            if (sscanf(line.c_str(), "x %d %f %d %d", &idx, &pa, &mu, &so) == 4 && idx >= 0 && idx < 4 && s.m[idx].index == idx) {
                s.m[idx].pan = pa < 0 ? 0 : pa > 1 ? 1 : pa;
                s.m[idx].mute = mu != 0;
                s.m[idx].solo = so != 0;
            }
        }
        else if (line.compare(0, 2, "m ") == 0) {
            MachineData m;
            int idx, ch, used = 0;
            float v[8];
            if (sscanf(line.c_str(), "m %d %d %f %f %f %f %f %f %f %f %n", &idx, &ch, &v[0], &v[1], &v[2], &v[3], &v[4], &v[5], &v[6],
                       &v[7], &used) >= 10 && used > 0 && idx >= 0 && idx < 4) {
                m.index = idx;
                m.ch = ch < 1 ? 1 : ch > 16 ? 16 : ch;
                m.lvl = v[0];
                for (int q = 0; q < 7; q++) m.ql[q] = v[q + 1];
                std::string rest = line.substr((size_t)used);
                size_t bar = rest.find('|');
                m.slug = rest.substr(0, bar);
                if (m.slug == "-") m.slug.clear();
                m.path = bar == std::string::npos ? "" : rest.substr(bar + 1);
                s.m[idx] = m;
                s.count++;
            }
        }
        if (!e) break;
    }
}

static bool setup_write(const char *file, const SetupData &s) {
    std::vector<uint8_t> b = {'F', 'M', '1', 'X'};
    put32(b, 1);
    put32(b, (uint32_t)s.kind);
    std::string t = setup_text(s);
    put32(b, (uint32_t)t.size());
    b.insert(b.end(), t.begin(), t.end());
    uint32_t nb = 0;
    for (int k = 0; k < 4; k++) if (s.m[k].index >= 0 && !s.m[k].flash.empty()) nb++;
    put32(b, nb);
    std::vector<uint8_t> packed;
    for (int k = 0; k < 4; k++) {
        const MachineData &m = s.m[k];
        if (m.index < 0 || m.flash.empty()) continue;
        rle_pack(m.flash, packed);
        put32(b, (uint32_t)m.index);
        put32(b, (uint32_t)m.slug.size());
        b.insert(b.end(), m.slug.begin(), m.slug.end());
        put32(b, (uint32_t)m.flash.size());
        put32(b, (uint32_t)packed.size());
        b.insert(b.end(), packed.begin(), packed.end());
    }
    std::string tmp = std::string(file) + ".part";
    FILE *f = fopen(tmp.c_str(), "wb");
    if (!f) return false;
    bool ok = fwrite(b.data(), 1, b.size(), f) == b.size();
    ok = (fclose(f) == 0) && ok;
    if (ok) ok = rename(tmp.c_str(), file) == 0;
    else remove(tmp.c_str());
    return ok;
}

static bool setup_read(const char *file, SetupData &s) {
    FILE *f = fopen(file, "rb");
    if (!f) return false;
    std::vector<uint8_t> b;
    uint8_t buf[65536];
    size_t n;
    while ((n = fread(buf, 1, sizeof buf, f)) > 0) { b.insert(b.end(), buf, buf + n); if (b.size() > (64u << 20)) break; }
    fclose(f);
    size_t i = 4;
    uint32_t ver, kind, tl;
    if (b.size() < 16 || memcmp(b.data(), "FM1X", 4)) return false;
    if (!get32(b.data(), b.size(), i, ver) || ver != 1 || !get32(b.data(), b.size(), i, kind) || !get32(b.data(), b.size(), i, tl)) return false;
    if (i + tl > b.size()) return false;
    std::string t((const char *)b.data() + i, tl);
    i += tl;
    s.kind = (int)kind;
    setup_parse_text(s, t.c_str());
    uint32_t nb;
    if (!get32(b.data(), b.size(), i, nb)) return true;
    for (uint32_t k = 0; k < nb && k < 4; k++) {
        uint32_t idx, sl, raw, pk;
        if (!get32(b.data(), b.size(), i, idx) || !get32(b.data(), b.size(), i, sl) || i + sl > b.size()) return true;
        std::string slug((const char *)b.data() + i, sl);
        i += sl;
        if (!get32(b.data(), b.size(), i, raw) || !get32(b.data(), b.size(), i, pk) || i + pk > b.size()) return true;
        if (idx < 4 && s.m[idx].slug == slug && raw <= (16u << 20)) rle_unpack(b.data() + i, pk, raw, s.m[idx].flash);
        i += pk;
    }
    return true;
}
