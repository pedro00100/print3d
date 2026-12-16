#!/bin/sh
# TOOL S03 part_new | Creates ./<part>/ in the CURRENT directory (the CAD workspace) with notes.md, gen.py and fea.json from templates (A02, A01, A03)
# USE: sh part_new.sh <part-name>  | OUT: prints the new folder path; refuses if it exists
# Create the folder for a new part with templates
# Each part lives in its own subfolder; part-specific files (scripts, notes, STL) go there, never in knowledge/.
set -eu
SK="$(cd "$(dirname "$0")/.." && pwd)"
name=$(printf '%s' "${1:?usage: part_new.sh <part-name>}" | tr 'A-Z ' 'a-z-' | tr -cd 'a-z0-9_-')
dir="$(pwd)/$name"
[ -e "$dir" ] && { echo "already exists: $dir (read its notes.md instead of starting from scratch)"; exit 1; }
mkdir -p "$dir"
cp "$SK/assets/part_notes_template.md" "$dir/notes.md"
cp "$SK/assets/part_gen_template.py" "$dir/gen.py"
cp "$SK/assets/part_fea_config_template.json" "$dir/fea.json"
sed -i "s/__PART__/$name/" "$dir/notes.md"
echo "$dir"
