"""MCP server (stdio, standard library only): search the Internet Archive for
freely licensed media and hand the official .torrent to qBittorrent through a
watched folder. It accepts Archive item IDs only, never URLs or magnet links."""
import json, os, re, sys, urllib.parse, urllib.request

WATCH = os.environ.get("WATCH_DIR", "/watch")
UA = {"User-Agent": "legal-sources-mcp/1.0"}
CC = re.compile(r"^https?://(www\.)?creativecommons\.org/(licenses|publicdomain)/", re.I)
PD = re.compile(r"^https?://(www\.)?creativecommons\.org/(publicdomain/|licenses/publicdomain)", re.I)
# kind: (Archive collection, licence the item must carry or None, watched folder, why it is allowed)
KINDS = {
    "music": ("netlabels", CC, "music", "netlabel release with a Creative Commons licence"),
    "concerts": ("etree", None, "music", "Live Music Archive: artists who allow non-commercial sharing"),
    "movies": ("feature_films", PD, "movies", "marked public domain by the uploader"),
    "tv": ("classic_tv", PD, "tv", "marked public domain by the uploader"),
    "audiobooks": ("librivoxaudio", None, "audiobooks", "LibriVox: public domain readings"),
}

def get(url, limit=20_000_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("response too large")
    return data

def first(v):
    return (v[0] if v else "") if isinstance(v, list) else (v or "")

def search(kind, query, limit=10):
    """Exact phrase first, then all words anywhere."""
    return _search(kind, query, limit, True) or _search(kind, query, limit, False)

def _search(kind, query, limit, phrase):
    coll, lic, _, why = KINDS[kind]
    words = " ".join(re.findall(r"\w+", query))
    if not words:
        raise ValueError("query needs at least one word")
    terms = f'"{words}"' if phrase else " AND ".join(f'"{w}"' for w in words.split())
    q = (f'collection:{coll} AND ({terms}) AND format:"Archive BitTorrent" '
         "AND NOT mediatype:collection AND NOT collection:stream_only AND NOT access-restricted-item:true")
    if lic is PD:
        q += " AND licenseurl:*publicdomain*"
    elif lic is CC:
        q += " AND licenseurl:*creativecommons*"
    p = [("q", q), ("rows", max(1, min(int(limit), 25))), ("output", "json"), ("sort[]", "downloads desc")]
    p += [("fl[]", f) for f in ("identifier", "title", "creator", "year", "licenseurl", "item_size")]
    docs = json.loads(get("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p)))["response"]["docs"]
    return [{"identifier": d["identifier"], "title": first(d.get("title")), "creator": first(d.get("creator")),
             "year": d.get("year"), "size_mb": round(int(d.get("item_size") or 0) / 1e6),
             "licence": first(d.get("licenseurl")) or why,
             "page": "https://archive.org/details/" + d["identifier"]} for d in docs]

def download(kind, identifier):
    coll, lic, folder, why = KINDS[kind]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,150}", identifier):
        raise ValueError("not an Internet Archive item ID")
    meta = json.loads(get(f"https://archive.org/metadata/{identifier}")).get("metadata")
    if not meta:
        raise ValueError("no such Internet Archive item")
    colls = meta.get("collection", [])
    colls = colls if isinstance(colls, list) else [colls]
    if "stream_only" in colls or first(meta.get("access-restricted-item")) == "true":
        raise ValueError("refused: the rights holder allows streaming only")
    if coll not in colls:
        raise ValueError(f"refused: item is not in the '{coll}' collection")
    licence = first(meta.get("licenseurl"))
    if lic and not lic.match(licence):
        raise ValueError(f"refused: licence is '{licence or 'missing'}'")
    name = f"{identifier}_archive.torrent"
    data = get(f"https://archive.org/download/{identifier}/{name}")
    if not data.startswith(b"d") or b"4:info" not in data:
        raise ValueError("the Archive did not return a torrent")
    dest = os.path.join(WATCH, folder)
    os.makedirs(dest, exist_ok=True)
    tmp = os.path.join(dest, name + ".part")
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, os.path.join(dest, name))
    return {"queued": first(meta.get("title")), "kind": kind, "licence": licence or why,
            "note": "handed to qBittorrent's watched folder; check qBittorrent for progress"}

KIND = {"type": "string", "enum": list(KINDS)}
TOOLS = [
    {"name": "search_legal_media", "description": "Search freely licensed music, live concerts, public domain movies, public domain classic TV and audiobooks on the Internet Archive.",
     "inputSchema": {"type": "object", "required": ["kind", "query"], "properties": {"kind": KIND, "query": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 25}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": True}},
    {"name": "download_legal_media", "description": "Queue one search result for download. Rechecks its collection and licence, and refuses anything else.",
     "inputSchema": {"type": "object", "required": ["kind", "identifier"], "properties": {"kind": KIND, "identifier": {"type": "string"}}},
     "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}},
]
FUNCS = {"search_legal_media": search, "download_legal_media": download}

def handle(m):
    method, p = m.get("method"), m.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "legal-sources", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        try:
            out, err = FUNCS[p["name"]](**(p.get("arguments") or {})), False
        except Exception as e:
            out, err = f"{type(e).__name__}: {e}", True
        return {"content": [{"type": "text", "text": out if err else json.dumps(out, ensure_ascii=False)}], "isError": err}
    return None

for line in sys.stdin:
    if not line.strip():
        continue
    msg = json.loads(line)
    if "id" not in msg or "method" not in msg:
        continue
    res = handle(msg)
    reply = {"jsonrpc": "2.0", "id": msg["id"]}
    reply.update({"result": res} if res is not None else {"error": {"code": -32601, "message": "method not found"}})
    print(json.dumps(reply), flush=True)
