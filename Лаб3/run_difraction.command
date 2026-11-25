#!/bin/zsh
# Запуск программы difraction.exe через Wine. Можно открыть двойным щелчком в Finder.
# Wine на Маке иногда падает при старте этой программы. Тогда скрипт сам её перезапускает.
cd "${0:A:h}/Работа 4 _ Difraction(27.10.2014)" || exit 1

# Terminal ставит LC_CTYPE=UTF-8 без языка, из-за этого вместо русских букв были знаки вопроса
unset LC_CTYPE LC_MESSAGES
export WINEPREFIX="$HOME/.wine-difraction" WINEDEBUG=-all LANG=ru_RU.UTF-8 LC_ALL=ru_RU.UTF-8
WINEBIN="$HOME/Applications/wine-devel/Wine Devel.app/Contents/Resources/wine/bin"
LOG="${TMPDIR:-/tmp}/difraction-wine.log"

for try in 1 2 3 4 5; do
  : > "$LOG"
  "$WINEBIN/wine" difraction.exe "$@" > "$LOG" 2>&1 &
  pid=$!
  while kill -0 $pid 2>/dev/null; do
    if grep -a -q 'Unhandled page fault' "$LOG"; then
      echo "Wine упал, перезапускаю программу, попытка $((try + 1))"
      "$WINEBIN/wineserver" -k
      wait $pid 2>/dev/null
      continue 2
    fi
    sleep 1
  done
  exit 0
done
echo "Программа упала 5 раз подряд, лог в $LOG"
