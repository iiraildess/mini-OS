#include "vfs.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PATH_MAX 1024
#define NAME_MAX 64
#define MAX_DEPTH 128

typedef enum {
    VFS_DIR = 1,
    VFS_FILE = 2
} VfsType;

typedef struct VfsNode {
    char name[NAME_MAX];
    VfsType type;
    struct VfsNode *parent;
    struct VfsNode *child;
    struct VfsNode *next;
    char *content;
} VfsNode;

static VfsNode *root;

static char *xstrdup(const char *s)
{
    size_t len = strlen(s) + 1;
    char *copy = malloc(len);
    if (copy != NULL) {
        memcpy(copy, s, len);
    }
    return copy;
}

static VfsNode *new_node(const char *name, VfsType type)
{
    VfsNode *node = calloc(1, sizeof(*node));
    if (node == NULL) {
        return NULL;
    }

    snprintf(node->name, sizeof(node->name), "%s", name);
    node->type = type;
    return node;
}

static VfsNode *find_child(VfsNode *dir, const char *name)
{
    for (VfsNode *child = dir->child; child != NULL; child = child->next) {
        if (strcmp(child->name, name) == 0) {
            return child;
        }
    }
    return NULL;
}

static void append_child(VfsNode *dir, VfsNode *child)
{
    child->parent = dir;
    child->next = dir->child;
    dir->child = child;
}

static void free_tree(VfsNode *node)
{
    if (node == NULL) {
        return;
    }

    VfsNode *child = node->child;
    while (child != NULL) {
        VfsNode *next = child->next;
        free_tree(child);
        child = next;
    }

    free(node->content);
    free(node);
}

static VfsNode *lookup_abs(const char *path)
{
    if (path == NULL || path[0] != '/') {
        return NULL;
    }
    if (strcmp(path, "/") == 0) {
        return root;
    }

    char tmp[PATH_MAX];
    snprintf(tmp, sizeof(tmp), "%s", path);

    VfsNode *cur = root;
    for (char *tok = strtok(tmp, "/"); tok != NULL; tok = strtok(NULL, "/")) {
        if (cur->type != VFS_DIR) {
            return NULL;
        }
        cur = find_child(cur, tok);
        if (cur == NULL) {
            return NULL;
        }
    }

    return cur;
}

int vfs_canonical(const char *cwd, const char *path, char *out, size_t out_size)
{
    if (cwd == NULL || cwd[0] != '/') {
        cwd = "/";
    }
    if (path == NULL || path[0] == '\0') {
        path = cwd;
    }

    char combined[PATH_MAX];
    if (path[0] == '/') {
        snprintf(combined, sizeof(combined), "%s", path);
    } else if (strcmp(cwd, "/") == 0) {
        snprintf(combined, sizeof(combined), "/%s", path);
    } else {
        snprintf(combined, sizeof(combined), "%s/%s", cwd, path);
    }

    char tmp[PATH_MAX];
    snprintf(tmp, sizeof(tmp), "%s", combined);

    static char parts[MAX_DEPTH][NAME_MAX];
    int count = 0;
    for (char *tok = strtok(tmp, "/"); tok != NULL; tok = strtok(NULL, "/")) {
        if (strcmp(tok, ".") == 0) {
            continue;
        }
        if (strcmp(tok, "..") == 0) {
            if (count > 0) {
                count--;
            }
            continue;
        }
        if (count >= MAX_DEPTH) {
            return -1;
        }
        snprintf(parts[count], NAME_MAX, "%s", tok);
        count++;
    }

    size_t used = 0;
    if (out_size == 0) {
        return -1;
    }
    out[0] = '\0';

    if (count == 0) {
        if (out_size < 2) {
            return -1;
        }
        strcpy(out, "/");
        return 0;
    }

    for (int i = 0; i < count; i++) {
        int n = snprintf(out + used, out_size - used, "/%s", parts[i]);
        if (n < 0 || (size_t)n >= out_size - used) {
            return -1;
        }
        used += (size_t)n;
    }

    return 0;
}

static int split_parent_base(const char *apath, char *parent_path, size_t parent_size,
                             char *base, size_t base_size)
{
    if (strcmp(apath, "/") == 0) {
        return -1;
    }

    const char *slash = strrchr(apath, '/');
    if (slash == NULL) {
        return -1;
    }

    size_t parent_len = (size_t)(slash - apath);
    if (parent_len == 0) {
        parent_len = 1;
    }
    if (parent_len >= parent_size || strlen(slash + 1) >= base_size) {
        return -1;
    }

    memcpy(parent_path, apath, parent_len);
    parent_path[parent_len] = '\0';
    if (parent_len == 1 && apath[0] == '/') {
        parent_path[0] = '/';
        parent_path[1] = '\0';
    }
    snprintf(base, base_size, "%s", slash + 1);

    if (base[0] == '\0' || strcmp(base, ".") == 0 || strcmp(base, "..") == 0) {
        return -1;
    }
    return 0;
}

static VfsNode *create_node(const char *cwd, const char *path, VfsType type)
{
    char apath[PATH_MAX];
    char parent_path[PATH_MAX];
    char base[NAME_MAX];

    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return NULL;
    }
    if (split_parent_base(apath, parent_path, sizeof(parent_path), base, sizeof(base)) != 0) {
        return NULL;
    }

    VfsNode *parent = lookup_abs(parent_path);
    if (parent == NULL || parent->type != VFS_DIR) {
        return NULL;
    }
    if (find_child(parent, base) != NULL) {
        return NULL;
    }

    VfsNode *node = new_node(base, type);
    if (node == NULL) {
        return NULL;
    }
    append_child(parent, node);
    return node;
}

void vfs_init(void)
{
    root = new_node("/", VFS_DIR);
    if (root == NULL) {
        fprintf(stderr, "falha ao criar raiz do VFS\n");
        exit(1);
    }

    vfs_mkdir("/", "bin");
    vfs_mkdir("/", "etc");
    vfs_mkdir("/", "home");
    vfs_mkdir("/home", "user");
    vfs_mkdir("/", "tmp");

    vfs_write("/", "/etc/motd", "Bem-vindo ao mini-OS. Digite 'help'.\n");
    vfs_write("/home/user", "notas.txt", "lista de compras: pao, leite, ovos\n");
    vfs_touch("/home/user", "todo.txt");
}

int vfs_is_dir(const char *cwd, const char *path)
{
    char apath[PATH_MAX];
    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return -1;
    }

    VfsNode *node = lookup_abs(apath);
    if (node == NULL) {
        return -1;
    }
    return node->type == VFS_DIR ? 1 : 0;
}

int vfs_mkdir(const char *cwd, const char *path)
{
    char apath[PATH_MAX];
    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return -1;
    }
    if (lookup_abs(apath) != NULL) {
        return -1;
    }
    return create_node(cwd, path, VFS_DIR) != NULL ? 0 : -1;
}

int vfs_touch(const char *cwd, const char *path)
{
    char apath[PATH_MAX];
    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return -1;
    }
    if (lookup_abs(apath) != NULL) {
        return 0;
    }
    return create_node(cwd, path, VFS_FILE) != NULL ? 0 : -1;
}

int vfs_write(const char *cwd, const char *path, const char *data)
{
    char apath[PATH_MAX];
    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return -1;
    }

    VfsNode *node = lookup_abs(apath);
    if (node == NULL) {
        node = create_node(cwd, path, VFS_FILE);
    }
    if (node == NULL || node->type != VFS_FILE) {
        return -1;
    }

    free(node->content);
    node->content = xstrdup(data != NULL ? data : "");
    return node->content != NULL ? 0 : -1;
}

char *vfs_read(const char *cwd, const char *path)
{
    char apath[PATH_MAX];
    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return NULL;
    }

    VfsNode *node = lookup_abs(apath);
    if (node == NULL || node->type != VFS_FILE) {
        return NULL;
    }
    return xstrdup(node->content != NULL ? node->content : "");
}

int vfs_remove(const char *cwd, const char *path)
{
    char apath[PATH_MAX];
    char parent_path[PATH_MAX];
    char base[NAME_MAX];

    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        return -1;
    }
    if (strcmp(apath, "/") == 0) {
        return -1;
    }
    if (split_parent_base(apath, parent_path, sizeof(parent_path), base, sizeof(base)) != 0) {
        return -1;
    }

    VfsNode *parent = lookup_abs(parent_path);
    if (parent == NULL || parent->type != VFS_DIR) {
        return -1;
    }

    VfsNode **link = &parent->child;
    while (*link != NULL) {
        if (strcmp((*link)->name, base) == 0) {
            VfsNode *victim = *link;
            *link = victim->next;
            victim->parent = NULL;
            victim->next = NULL;
            free_tree(victim);
            return 0;
        }
        link = &(*link)->next;
    }

    return -1;
}

void vfs_list(const char *cwd, const char *path)
{
    char apath[PATH_MAX];
    if (vfs_canonical(cwd, path, apath, sizeof(apath)) != 0) {
        puts("caminho invalido");
        return;
    }

    VfsNode *node = lookup_abs(apath);
    if (node == NULL) {
        puts("nao encontrado");
        return;
    }
    if (node->type == VFS_FILE) {
        puts(node->name);
        return;
    }
    if (node->child == NULL) {
        puts("(vazio)");
        return;
    }

    for (VfsNode *child = node->child; child != NULL; child = child->next) {
        if (child->type == VFS_DIR) {
            printf("%s/\n", child->name);
        } else {
            printf("%s\n", child->name);
        }
    }
}
