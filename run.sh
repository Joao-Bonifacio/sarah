#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

eval "$(conda shell.bash hook)"

if ! conda env list | grep -q "^sarah "; then
    echo "Criando ambiente conda sarah..."
    conda create -n sarah python=3.11 -y
fi

conda activate sarah

REQUIRED_PACKAGES="ollama faster-whisper kokoro sounddevice numpy"
MISSING=""

for pkg in $REQUIRED_PACKAGES; do
    if ! python -c "import ${pkg//-/_}" 2>/dev/null; then
        MISSING="$MISSING $pkg"
    fi
done

if [ -n "$MISSING" ]; then
    echo "Instalando dependências faltantes:$MISSING"
    pip install $MISSING
fi

cd "$SCRIPT_DIR"
python sarah.py "$@"
