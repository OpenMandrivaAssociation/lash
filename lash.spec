# The LTO configure workaround rewrites this ancient libtool script into a
# command that starts with -e, so the shared library is never produced.
%global _disable_lto 1

%define major 1
# ladish already publishes lib64lash1 1.3. Its SONAME is liblash.so.
# This library's SONAME is liblash.so.1, so it needs a different package name.
%define libname %mklibname %{name} 1.1

Summary:	Linux Audio Session Handler
Name:		lash
Requires:	python%{pyver}dist(dbus-python)
Version:	0.6.0
Release:	0.rc2.5
License:	GPLv2+
Group:		Sound
URL:		https://www.nongnu.org/lash/
#Source0:	http://download.savannah.gnu.org/releases/%name/%{name}-%{version}.tar.bz2
Source0:	http://download.savannah.gnu.org/releases/%name/%{name}-%{version}_rc2.tar.bz2
Patch0:		lash-0.6.0-no-static-lib.patch
Patch1:		lash-0.6.0-gcc47.patch
Patch2:		lash-0.5.4-mga-texi2html_Makefile.am.patch
Patch3:		lash-0.6.0-fix-format-string.patch
#on aarch64 not provided 'gregs' or may be it have other name? 
Patch4:		lash-0.6.0-arm-compile.patch
# lash_control is Python 2 syntax and mixes tabs with spaces
Patch5:		lash-0.6.0-python3-control.patch

BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool-base
BuildRequires:	slibtool
BuildRequires:	make
BuildRequires:	texi2html
BuildRequires:	pkgconfig(alsa)
BuildRequires:	libxml2-devel
BuildRequires:	readline-devel 
BuildRequires:	imagemagick
BuildRequires:	pkgconfig(gtk+-2.0)
BuildRequires:	pkgconfig(jack)
BuildRequires:	pkgconfig(uuid)
BuildRequires:	pkgconfig(libtirpc)
BuildRequires:	pkgconfig(dbus-1)
BuildRequires:	swig

%description
LASH is a session management system for JACK and ALSA audio applications on
GNU/Linux. Its aim is to allow you to have many different audio programs
running at once, to save their setup, close them down and then easily reload
the setup at some other time. LASH doesn't deal with any kind of audio data
itself; it just runs programs, deals with saving/loading (arbitrary) data and
connects different kinds of virtual audio ports together (currently JACK and
ALSA sequencer ports). It can also be used to move entire sessions between
computers, or post sessions on the Internet for download.

%package -n %{libname}
Summary:	Dynamic libraries from %{name}
Group:		System/Libraries

%description -n %{libname}
Dynamic libraries from %{name}.

%prep
%setup -qn %{name}-%{version}.594
%patch 0 -p1
%patch 1 -p1
%patch 2 -p0
%patch 3 -p1
%patch 5 -p1

%ifarch %{armx}
%patch 4 -p1
%endif
%build
autoreconf -fi -Im4

# xdrmem_create and xdr_double come from libtirpc, not libc.
# lash_synth calls sin and exp.
export LIBS="-ltirpc -lm"
%configure	--disable-static --without-python

%make_build LIBTOOL=slibtool-shared
										
%install
%make_install LIBTOOL=slibtool-shared

#menu
mkdir -p %{buildroot}%{_datadir}/applications
cat > %{buildroot}%{_datadir}/applications/%{name}.desktop << EOF
[Desktop Entry]
Name=%{name}
Comment=%{summary}
Exec=%{_bindir}/%{name}_panel
Icon=%{name}
Terminal=false
Type=Application
Categories=AudioVideo;Audio;AudioVideoEditing;
EOF

#icons
mkdir -p %{buildroot}%{_iconsdir}/hicolor/{16x16,32x32,48x48}/apps
cp icons/lash_48px.png %{buildroot}%{_iconsdir}/hicolor/48x48/apps/%{name}.png
convert -size 32x32 icons/lash_96px.png %{buildroot}%{_iconsdir}/hicolor/32x32/apps/%{name}.png
cp icons/lash_16px.png %{buildroot}%{_iconsdir}/hicolor/16x16/apps/%{name}.png

find %{buildroot} -name '*.la' -delete

# Development files collide with ladish: liblash.so, the headers, and the pc file.
rm -f %{buildroot}%{_libdir}/liblash.so
rm -f %{buildroot}%{_libdir}/pkgconfig/lash-1.0.pc
rmdir %{buildroot}%{_libdir}/pkgconfig 2>/dev/null || :
rm -rf %{buildroot}%{_includedir}/lash-1.0
rmdir %{buildroot}%{_includedir} 2>/dev/null || :

#% find_lang %{name}

%files
# -f %{name}.lang
%doc AUTHORS ChangeLog NEWS README README.SECURITY TODO
%{_bindir}/*
%{_datadir}/%{name}
%{_datadir}/dbus-1/services/*.service
%{_datadir}/applications/%{name}.desktop
%{_iconsdir}/hicolor/*/apps/%{name}.png

%files -n %{libname}
%{_libdir}/*.so.%{major}*
