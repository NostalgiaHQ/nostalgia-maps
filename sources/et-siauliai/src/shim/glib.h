// The few things q3map2 takes from glib, for a Mac without it.
#pragma once
#include <dirent.h>
#include <cstdlib>
#include <cstring>
typedef char gchar; typedef size_t gsize; typedef ssize_t gssize; typedef int gboolean;
#ifndef TRUE
#define TRUE 1
#define FALSE 0
#endif
 struct GError;
struct GDir { DIR *d; };
inline GDir *g_dir_open(const char *path, unsigned, GError **) { DIR *d = opendir(path && *path ? path : "."); return d ? new GDir{ d } : nullptr; }
inline const char *g_dir_read_name(GDir *g) { while (dirent *e = readdir(g->d)) if (strcmp(e->d_name, ".") && strcmp(e->d_name, "..")) return e->d_name; return nullptr; }
inline void g_dir_close(GDir *g) { closedir(g->d); delete g; }
inline void g_free(void *p) { free(p); }
inline gchar *g_locale_to_utf8(const gchar *s, gssize, gsize *, gsize *, GError **) { return strdup(s); }
