#!/usr/bin/env bash
# proof-anywhere: Lean 4 on Android via proot-distro
#
# Run this script inside Termux on Android.
# It installs proot-distro (if needed), sets up Ubuntu, and installs Lean 4.
#
# Usage:
#   ./setup/termux-proot-lean.sh          # Full setup
#   ./setup/termux-proot-lean.sh --status # Check what's installed
#   ./setup/termux-proot-lean.sh --help   # Show help

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*" >&2; }

show_help() {
    echo "proof-anywhere: Lean 4 on Android via proot-distro"
    echo ""
    echo "Usage:"
    echo "  $0            Full setup (install proot-distro + Ubuntu + elan + Lean)"
    echo "  $0 --status   Check what's installed"
    echo "  $0 --login    Login to the Ubuntu environment"
    echo "  $0 --help     Show this help"
    echo ""
    echo "After setup, use: proot-distro login ubuntu"
    echo "Then: lean --version"
}

check_termux() {
    if [ ! -d "/data/data/com.termux" ]; then
        error "This script must be run inside Termux on Android."
        exit 1
    fi
}

check_status() {
    echo "=== proof-anywhere status ==="
    echo ""

    # proot-distro
    if command -v proot-distro &>/dev/null; then
        echo -e "proot-distro: ${GREEN}installed${NC}"
    else
        echo -e "proot-distro: ${RED}not installed${NC}"
    fi

    # Ubuntu distro (check installed list specifically, not available list)
    if proot-distro list --installed 2>/dev/null | grep -q '^ubuntu' \
       || proot-distro list 2>/dev/null | grep -A1 '^ubuntu' | grep -q -i 'installed: *true'; then
        echo -e "Ubuntu (proot): ${GREEN}installed${NC}"
    else
        echo -e "Ubuntu (proot): ${RED}not installed${NC}"
    fi

    # Check inside proot for Lean — must source elan env, ~/.elan/bin is not on default PATH
    if proot-distro login ubuntu -- bash -c 'source ~/.elan/env 2>/dev/null; command -v lean >/dev/null' &>/dev/null; then
        local lean_ver
        lean_ver=$(proot-distro login ubuntu -- bash -c 'source ~/.elan/env 2>/dev/null; lean --version 2>/dev/null' 2>/dev/null || echo "unknown")
        echo -e "Lean 4 (in proot): ${GREEN}installed${NC} — $lean_ver"
    else
        echo -e "Lean 4 (in proot): ${RED}not installed${NC}"
    fi

    echo ""
}

install_proot_distro() {
    if command -v proot-distro &>/dev/null; then
        info "proot-distro already installed."
    else
        info "Installing proot-distro..."
        pkg update -y
        pkg install proot-distro -y
        info "proot-distro installed."
    fi
}

install_ubuntu() {
    if proot-distro list --installed 2>/dev/null | grep -q '^ubuntu' \
       || proot-distro list 2>/dev/null | grep -A1 '^ubuntu' | grep -q -i 'installed: *true'; then
        info "Ubuntu already installed in proot-distro."
    else
        # Pre-flight disk check — Ubuntu + Lean toolchain needs ~2.5 GB
        local avail_kb
        avail_kb=$(df -Pk "$HOME" 2>/dev/null | awk 'NR==2 {print $4}')
        if [ -n "${avail_kb:-}" ] && [ "$avail_kb" -lt 3145728 ]; then
            warn "Low free space in \$HOME: $((avail_kb/1024)) MB available, ~3 GB recommended."
            warn "Install may fail mid-download. Free space and re-run, or continue at your own risk."
            read -r -p "Continue anyway? [y/N] " reply
            [[ "$reply" =~ ^[Yy]$ ]] || { error "Aborted by user."; exit 1; }
        fi
        info "Installing Ubuntu in proot-distro (this may take a few minutes, ~600 MB download)..."
        proot-distro install ubuntu
        info "Ubuntu installed."
    fi
}

install_lean_in_proot() {
    info "Installing elan + Lean 4 inside Ubuntu proot..."
    proot-distro login ubuntu -- bash -c '
        # Install prerequisites — noninteractive to avoid tzdata/debconf hangs
        export DEBIAN_FRONTEND=noninteractive
        apt-get update -y
        apt-get install -y --no-install-recommends curl ca-certificates git

        # Install elan (Lean version manager)
        if [ ! -d "$HOME/.elan" ]; then
            curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain stable
        else
            echo "elan already installed."
        fi

        # Source elan
        source "$HOME/.elan/env"

        # Verify
        echo ""
        echo "=== Verification ==="
        elan --version
        lean --version
        lake --version
        echo ""
        echo "Lean 4 is ready. Use: proot-distro login ubuntu"
    '
    info "Done. Lean 4 is installed in the Ubuntu proot environment."
}

do_login() {
    info "Logging into Ubuntu proot environment..."
    info "Run 'source ~/.elan/env && lean --version' to verify Lean."
    proot-distro login ubuntu
}

# Main
case "${1:-}" in
    --help|-h)
        show_help
        ;;
    --status|-s)
        check_termux
        check_status
        ;;
    --login|-l)
        check_termux
        do_login
        ;;
    "")
        check_termux
        info "proof-anywhere: Setting up Lean 4 on Android"
        echo ""
        install_proot_distro
        install_ubuntu
        install_lean_in_proot
        echo ""
        info "Setup complete. To use Lean:"
        echo "  proot-distro login ubuntu"
        echo "  source ~/.elan/env"
        echo "  lean --version"
        ;;
    *)
        error "Unknown option: $1"
        show_help
        exit 1
        ;;
esac
