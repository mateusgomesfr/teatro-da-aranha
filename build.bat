@echo off

set FONTES=lista.c pilha.c fila.c

gcc -Wall -Wextra -shared -static-libgcc -o librpg.dll %FONTES%
if errorlevel 1 exit /b 1

gcc -Wall -Wextra -o main.exe main.c %FONTES%
if errorlevel 1 exit /b 1

echo Compilado: librpg.dll e main.exe
