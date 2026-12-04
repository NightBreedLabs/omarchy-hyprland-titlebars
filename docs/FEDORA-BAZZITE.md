# Installing on Fedora and Bazzite

- Build against the **exact Hyprland build** that will load the plugin, including the RPM epoch, version, release, architecture, and package source. The plugin checks the Hyprland ABI hash at load time. This release targets the Hyprland 0.56 Lua API.
- Use a package source that supplies both the compositor and matching development headers. Check the versions available for your Fedora release and architecture before building. The [Fedora package listing](https://packages.fedoraproject.org/pkgs/hyprland/hyprland/) includes older releases of Hyprland.

## Fedora RPM

- From a checkout of this repository, install the build tools and headers. These commands assume the target `hyprland` RPM is installed and its package source is available to DNF.

  ```bash
  hyprland_evr=$(rpm -q --qf '%{EVR}' "hyprland.$(uname -m)")
  sudo dnf install rpm-build cmake cmake-rpm-macros gcc-c++ pkgconf-pkg-config \
    "hyprland-devel-$hyprland_evr.$(uname -m)" \
    'pkgconfig(hyprland)' 'pkgconfig(hyprgraphics)' 'pkgconfig(libdrm)' \
    'pkgconfig(libinput)' 'pkgconfig(libudev)' 'pkgconfig(pixman-1)' \
    'pkgconfig(wayland-server)' 'pkgconfig(xkbcommon)'
  ```

- Build from the release tag specified by the spec. Run this from the repository root. If the tag is missing, fetch it with `git fetch origin tag v0.7.4` first.

  ```bash
  name=omarchy-hyprland-titlebars
  version=0.7.4
  topdir=$(mktemp -d "$HOME/titlebars-rpmbuild.XXXXXX")
  mkdir -p "$topdir/SOURCES"
  git archive --format=tar.gz --prefix="$name-$version/" \
    -o "$topdir/SOURCES/$name-$version.tar.gz" "v$version"
  rpmbuild -bb --define "_topdir $topdir" --define "hyprland_evr $hyprland_evr" \
    "packaging/fedora/$name.spec"
  ```

- Find the main RPM under the printed build directory, inspect its Hyprland requirement, and install it. The glob selects the plugin RPM and leaves out the debug packages.

  ```bash
  printf '%s\n' "$topdir/RPMS"
  rpm -qpR "$topdir"/RPMS/*/omarchy-hyprland-titlebars-0.7.4-*.rpm
  sudo dnf install "$topdir"/RPMS/*/omarchy-hyprland-titlebars-0.7.4-*.rpm
  rpm -ql omarchy-hyprland-titlebars
  ```

- Omarchy uses `/usr/lib/omarchy-hyprland-titlebars/titlebars.so` even on Fedora systems whose standard 64-bit library directory is `/usr/lib64`. The RPM installs to Omarchy’s path and includes the README and both licenses.
- Rebuild before loading the plugin into a newly updated Hyprland. Increment the spec’s `Release` when rebuilding the same plugin version for a different Hyprland build so the new RPM can upgrade the old one.

## Bazzite with Distrobox and a user-local install

- Start with a working **host Hyprland session**. On the host, identify the compositor build and distribution. Keep the commit and package details for comparison inside the container.

  ```bash
  hyprctl version
  rpm -E %fedora
  rpm -q --qf '%{NAME} %{EVR}.%{ARCH}\n' "hyprland.$(uname -m)"
  ```

- Use a [Fedora Distrobox](https://docs.bazzite.gg/Installing_and_Managing_Software/Distrobox/) with the Fedora release and architecture of the host compositor’s packages. The example uses Fedora 45. Run it from the host and change the tag as needed. Keep the default shared home so the installed library is visible to the host.

  ```bash
  distrobox create --name titlebars-build --image registry.fedoraproject.org/fedora:45
  distrobox enter titlebars-build
  ```

- Inside the box, make the host compositor’s package source available. Substitute the recorded host EVR below, then check that the compositor RPM and headers match. If the host compositor was built outside RPM, use headers and dependencies from that exact host build instead. Skip loading if a matching build environment is unavailable.

  ```bash
  hyprland_evr='<host EVR>'
  arch=$(uname -m)
  sudo dnf install "hyprland-$hyprland_evr.$arch" "hyprland-devel-$hyprland_evr.$arch" \
    cmake gcc-c++ ninja-build pkgconf-pkg-config \
    'pkgconfig(hyprland)' 'pkgconfig(hyprgraphics)' 'pkgconfig(libdrm)' \
    'pkgconfig(libinput)' 'pkgconfig(libudev)' 'pkgconfig(pixman-1)' \
    'pkgconfig(wayland-server)' 'pkgconfig(xkbcommon)'
  rpm -q --qf '%{NAME} %{EVR}.%{ARCH}\n' "hyprland.$arch" "hyprland-devel.$arch"
  Hyprland --version
  ```

- In the shared checkout inside the box, build and install to your home directory. Stop any session using an earlier copy before replacing it. The build tools and their packages live in the container. The resulting `.so` will be loaded by the **host** compositor and needs compatible runtime libraries on the host.

  ```bash
  build_dir=$(mktemp -d "$HOME/titlebars-build.XXXXXX")
  cmake -S . -B "$build_dir" -G Ninja -DCMAKE_BUILD_TYPE=Release
  cmake --build "$build_dir"
  cmake --install "$build_dir" --prefix "$HOME/.local"
  exit
  ```

- Back on the Bazzite host, check the library’s dependencies with `ldd "$HOME/.local/lib/omarchy-hyprland-titlebars/titlebars.so"`. Resolve any missing libraries or version errors before loading it. Repeat the build and install after changing the host Hyprland build.

## Load, verify, and remove

- For a standalone Hyprland config, put the following in `~/.config/hypr/hyprland.lua` (or the equivalent under `$XDG_CONFIG_HOME`). For the Fedora RPM, replace the first line with `hl.plugin.load("/usr/lib/omarchy-hyprland-titlebars/titlebars.so")`. If using Omarchy’s config, keep its existing loader and settings. With the Bazzite local install, point that existing loader to the absolute path under your home instead.

  ```lua
  hl.plugin.load(os.getenv("HOME") .. "/.local/lib/omarchy-hyprland-titlebars/titlebars.so")
  hl.config({ plugin = { hyprbars = { enabled = true } } })
  ```

- Run `hyprctl reload`, check `hyprctl configerrors` and `hyprctl plugin list`, then float a window and check for a titlebar. Omarchy loads the plugin when the workspace enters floating mode. See the [upstream README](../README.md#verifying) for the nested-session verifier.
- To remove, take out the load call and its plugin settings, then restart the Hyprland session to unload the library. On Fedora, run `sudo dnf remove omarchy-hyprland-titlebars`. For a local install, remove `~/.local/lib/omarchy-hyprland-titlebars/titlebars.so`.
