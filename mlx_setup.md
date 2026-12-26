# MLX setup for `pacman_easy_start`

How to install MiniLibX (the 42 `mlx` Python module) from scratch on a **42 campus
machine**: Ubuntu 22.04, X11 session, no `sudo`. Following these steps in order avoids
the two errors explained at the end.

Use a **normal terminal**, not the one inside VS Code. On campus, VS Code runs in a
Flatpak with different system libraries, so the build can fail or behave differently there.

## 1. Check your session type

```sh
echo $XDG_SESSION_TYPE
```

This guide is for `x11`. MLX must be built for the session you use: `x11` needs the
`xcb` backend, `wayland` needs the `wayland` backend.

## 2. Create the virtual environment

From the project root (the folder that contains `pacman_easy_start/`):

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Never run `pip install mlx`: that installs Apple's machine-learning library, which has
the same name.

## 3. Get the missing X11 files (no `sudo`)

The XCB backend needs `libxcb-keysyms1-dev`, which campus machines may not have.
Download it and unpack it in your home folder:

```sh
mkdir -p ~/xcbdev
(cd ~/xcbdev && apt download libxcb-keysyms1-dev && dpkg-deb -x libxcb-keysyms1-dev_*.deb .)
```

A `Permission denied` warning about `/etc/apt/preferences.d/mozilla` is harmless.

With `sudo`, you can run `sudo apt install libxcb-keysyms1-dev` instead.

## 4. Download and build MLX

Still in the project root:

```sh
git clone https://github.com/42school/mlx_CLXV.git
echo "BACKEND=xcb" > mlx_CLXV/.mlx_config.mk

make -C mlx_CLXV re \
  CFLAGS="-I$HOME/xcbdev/usr/include" \
  LDFLAGS="-L$HOME/xcbdev/usr/lib/x86_64-linux-gnu"
```

Do **not** run `./configure.sh` on its own first. If the XCB files are missing, it
selects Wayland by itself, and that causes both errors below.

In the output, `xcb/xcb_keysyms.h` and `-lxcb-keysyms` must both say `found`.

## 5. Install the Python packages

```sh
pip install --force-reinstall mlx_CLXV/mlx-*.whl
pip install pacman_easy_start/mazegenerator-2.1.0-py3-none-any.whl
```

Repeat the first line every time you rebuild MLX. Otherwise the venv keeps the old version.

## 6. Check it

```sh
ldd .venv/lib/python3*/site-packages/mlx/libmlx.so | grep -E 'libxcb|libbsd|wayland'
```

You should see `libxcb` and `libbsd`, and **no** `wayland`. Then test a window:

```sh
python3 check_install.py
```

A small window opens and closes after about 3 seconds.

## 7. Run the game

```sh
python3 pacman_easy_start/pacman_gui.py
```

In a new terminal, run `source .venv/bin/activate` first.

## The errors this avoids

### `OSError: ... libmlx.so: undefined symbol: strlcpy`

MLX uses the function `strlcpy`. Ubuntu 22.04's C library (glibc 2.35) doesn't have it,
so it must come from `libbsd`. MLX's Makefile links `libbsd` for XCB but forgets it for
Wayland. The build still succeeds, and the error only appears when Python loads MLX.

**Fix:** build with XCB (steps 3 to 5). If you really need Wayland, add `-lbsd` to the end
of the `LIBS_BACKEND=-lwayland-client ...` line in `mlx_CLXV/Makefile`, then rebuild
and reinstall.

### `Mlx init: Can't initialize backend`

MLX couldn't connect to the display. Usually it was built for Wayland but the session
is X11.

**Fix:** use the `ldd` command in step 6. If it shows `wayland`, redo steps 3 to 5.
