# Pass --define 'hyprland_evr EPOCH:VERSION-RELEASE' for the target build.
%{!?hyprland_evr:%{error:Define hyprland_evr using the target Hyprland RPM EVR}}

# CMake and the Omarchy Lua loader both use /usr/lib on every architecture.
%global plugin_dir %{_prefix}/lib/%{name}
%global __provides_exclude_from ^%{plugin_dir}/.*$

Name:           omarchy-hyprland-titlebars
Version:        0.7.4
Release:        1%{?dist}
Summary:        Window titlebars for Omarchy's floating workspace mode
License:        BSD-3-Clause AND MIT
URL:            https://github.com/omacom/omarchy-hyprland-titlebars
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  cmake >= 3.27
BuildRequires:  cmake-rpm-macros
BuildRequires:  gcc-c++
BuildRequires:  hyprland%{?_isa} = %{hyprland_evr}
BuildRequires:  hyprland-devel%{?_isa} = %{hyprland_evr}
BuildRequires:  pkgconf-pkg-config
BuildRequires:  pkgconfig(hyprland)
BuildRequires:  pkgconfig(hyprgraphics)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(xkbcommon)

Requires:       hyprland%{?_isa} = %{hyprland_evr}

%description
A native Hyprland plugin that draws and manages window titlebars in Omarchy's
floating workspace mode. It registers as hyprbars for the existing Omarchy Lua
configuration.

%prep
%autosetup

%build
%cmake
%cmake_build

%install
%cmake_install

%files
%license LICENSE LICENSE.MIT
%doc README.md
%dir %{plugin_dir}
%{plugin_dir}/titlebars.so
