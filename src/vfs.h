#ifndef VFS_H
#define VFS_H

#include <stddef.h>

void vfs_init(void);
int vfs_is_dir(const char *cwd, const char *path);
int vfs_mkdir(const char *cwd, const char *path);
int vfs_touch(const char *cwd, const char *path);
int vfs_write(const char *cwd, const char *path, const char *data);
char *vfs_read(const char *cwd, const char *path);
int vfs_remove(const char *cwd, const char *path);
void vfs_list(const char *cwd, const char *path);
int vfs_canonical(const char *cwd, const char *path, char *out, size_t out_size);

#endif
