# TyronDoki

**Doki Doki Mod Development Studio**

TyronDoki is an independent desktop tool for organizing and creating visual-novel mods, with planned export support for Ren'Py 6, 7, and 8.

## Status

Early development — Beta 0.1 starter scaffold.

## Features planned

- Project creation and saving
- Folder-based `.chr` character format
- Character manager
- Dialogue and scene editors
- Ren'Py export profiles (6, 7, and 8)

## Run from source

Requires Python 3.10 or newer.

```bash
python -m pip install -r requirements.txt
python main.py
```

## Character format

A character is stored as a folder ending in `.chr`, containing a `character.json` file and optional asset folders. See `characters.chrs/README.md`.

## Important

TyronDoki is an independent fan-made tool and is not affiliated with Team Salvato or the creators of Doki Doki Literature Club. Users are responsible for ensuring they have the rights to any assets they import or distribute. No DDLC game assets are included.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
