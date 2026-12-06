#!/bin/sh
# Basic apps + Flathub for the software center. Run on the phone as root.
set -e
apk add firefox-esr mobile-config-firefox gnome-calculator gnome-text-editor gnome-clocks loupe \
  gnome-console nautilus gnome-calendar gnome-weather papers snapshot flatpak gnome-software-plugin-flatpak
flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak update --system --appstream 2>&1 | tail -3
echo APPS-OK
