Name:           maplibre-native-c
Version:        0.202612.5
Release:        1%{?dist}
Summary:        MapLibre Native C API
License:        BSD-2-Clause
Group:          Libraries/Geosciences
URL:            https://github.com/maplibre/maplibre-native-ffi
Source0:        %{name}-%{version}.tar.bz2

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)

Requires(post): /sbin/ldconfig
Requires(postun): /sbin/ldconfig

%description
C API of the mln-rs MapLibre renderer, built for OpenGL ES.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config file for the MapLibre Native C API.

%prep
%setup -q -n %{name}-%{version}/maplibre-native-ffi

%build
export CARGO_HOME=/usr/local/cargo
export PATH="/usr/local/bin:${PATH}"
export CARGO_TERM_COLOR=never
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,-soname,libmaplibre_native_c.so.0"

cd third_party/mln-rs
test -f ffi/c/include/maplibre_native_c.h
test -f Cargo.lock
cargo build --release --locked -p mln-rs-c --no-default-features --features gl

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_libdir}/pkgconfig
mkdir -p %{buildroot}%{_includedir}

install -m 755 third_party/mln-rs/target/release/libmaplibre_native_c.so \
    %{buildroot}%{_libdir}/libmaplibre_native_c.so.%{version}
ln -s libmaplibre_native_c.so.%{version} \
    %{buildroot}%{_libdir}/libmaplibre_native_c.so.0
ln -s libmaplibre_native_c.so.0 \
    %{buildroot}%{_libdir}/libmaplibre_native_c.so

cp -a include/maplibre_native_c.h %{buildroot}%{_includedir}/
cp -a include/maplibre_native_c %{buildroot}%{_includedir}/
rm -f %{buildroot}%{_includedir}/maplibre_native_c/.clang-tidy

cat > %{buildroot}%{_libdir}/pkgconfig/maplibre-native-c.pc << EOF
prefix=%{_prefix}
exec_prefix=%{_prefix}
libdir=%{_libdir}
includedir=%{_includedir}

Name: maplibre-native-c
Description: MapLibre Native C API
Version: %{version}
Cflags: -I\${includedir}
Libs: -L\${libdir} -lmaplibre_native_c
EOF

%post -p /sbin/ldconfig

%postun -p /sbin/ldconfig

%files
%license LICENSE
%{_libdir}/libmaplibre_native_c.so.%{version}
%{_libdir}/libmaplibre_native_c.so.0

%files devel
%{_libdir}/libmaplibre_native_c.so
%{_includedir}/maplibre_native_c.h
%{_includedir}/maplibre_native_c
%{_libdir}/pkgconfig/maplibre-native-c.pc

%changelog
* Wed Dec 23 2026 Czarek Nakamoto <cyjan@mrcyjanek.net> - 0.202612.5-1
- Initial Sailfish OS package of maplibre-native-ffi v0.202612.5
