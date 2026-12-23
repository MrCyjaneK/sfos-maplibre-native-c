#!/bin/sh
set -eu

RUST_VERSION=1.100.1
PREFIX=/usr/local
DIST=https://static.rust-lang.org/dist

export CARGO_HOME=/usr/local/cargo
export PATH="${PREFIX}/bin:/usr/local/bin:${PATH}"

case $(uname -m) in
x86_64)
	target=x86_64-unknown-linux-gnu
	sha256=cf0d1dc00dbccc0bc63ec0bdb3da8bafe3e969cb3fbfa36dc5e6205467a50fea
	;;
i486|i686)
	target=i686-unknown-linux-gnu
	sha256=fef1da313a62075dc00e4302a278c2655ca56b248e7e2c0859b062e7a12f7fea
	zypper --non-interactive install --no-recommends libatomic
	;;
aarch64|arm64)
	target=aarch64-unknown-linux-gnu
	sha256=480fe52727ce7372f0b2597c24e462bb3f25d1dc534a05c3e003cf7254e69153
	;;
armv7l|armv7hl)
	target=armv7-unknown-linux-gnueabihf
	sha256=eae788991b86c2a4e7a9e7c998b0492fafd75b39b2c44df7aa5ce5e30de0adb9
	zypper --non-interactive install --no-recommends libatomic
	;;
*)
	echo "unsupported architecture: $(uname -m)" >&2
	exit 1
	;;
esac

if ! "${PREFIX}/bin/rustc" --version >/dev/null 2>&1; then
	zypper --non-interactive install --no-recommends xz

	archive="rust-${RUST_VERSION}-${target}.tar.xz"
	tmpdir=$(mktemp -d)
	trap 'rm -rf "$tmpdir"' EXIT

	curl --proto '=https' --tlsv1.2 -fsSL -o "${tmpdir}/${archive}" \
		"${DIST}/${archive}"
	echo "${sha256}  ${tmpdir}/${archive}" | sha256sum -c

	tar -xJf "${tmpdir}/${archive}" -C "$tmpdir"
	"${tmpdir}/rust-${RUST_VERSION}-${target}/install.sh" \
		--prefix="$PREFIX" --without=rust-docs
fi
rustc --version

ln -sfn "${PREFIX}/bin/rustc" /usr/bin/rustc
ln -sfn "${PREFIX}/bin/cargo" /usr/bin/cargo
mkdir -p "$CARGO_HOME"

cat > /etc/profile.d/mln-rs-rust.sh << 'EOF'
export CARGO_HOME=/usr/local/cargo
export PATH="/usr/local/bin:${PATH}"
EOF
