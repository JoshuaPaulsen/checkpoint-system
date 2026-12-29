#!/usr/bin/env python3
"""Fails when CheckpointRing watches only the first "player" in the scene: with two players, or a bot, the others run
through and nothing happens. Usage: python3 scripts/check_ring.py [--selftest]"""
import pathlib, re, sys

FILE = pathlib.Path(__file__).resolve().parent.parent / "Code/CheckpointRing.cs"


def broken(src):
    code = re.sub(r"//[^\n]*", "", src)
    if re.search(r"First(OrDefault)?\(\s*go\s*=>\s*go\.Tags\.Has\(\s*\"player\"\s*\)\s*\)", code):
        return "takes the first \"player\" and ignores the rest"
    if "IsProxy" not in code:
        return "counts other people's pawns"
    if "Network.Owner" in code or '"bot"' not in code:
        return "does not tell bots by their tag (the host owns its bots, and its own pawn can have no owner)"
    return ""


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        assert broken('var p = all.FirstOrDefault( go => go.Tags.Has( "player" ) ); // IsProxy')
        assert broken('all.Any( go => go.Tags.Has( "player" ) && near )')
        assert broken('all.Any( go => go.Tags.Has( "player" ) && !go.IsProxy && go.Network.Owner is not null && near )')
        assert broken('all.Any( go => go.Tags.Has( "player" ) && !go.IsProxy && near )')
        assert not broken('all.Any( go => go.Tags.Has( "player" ) && !go.IsProxy && !go.Tags.Has( "bot" ) && near )')
        print("selftest ok")
    why = broken(FILE.read_text(encoding="utf-8", errors="replace"))
    print(f"CheckpointRing: {why}" if why else "CheckpointRing: watches every player on this machine")
    sys.exit(1 if why else 0)
