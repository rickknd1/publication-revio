"""Accès à l'API officielle Meta (Instagram et Page Facebook Revio). Les clés viennent des secrets GitHub."""
import datetime as dt, json, os, time, urllib.error, urllib.parse, urllib.request

V = "v26.0"
B = f"https://graph.facebook.com/{V}"
TZ = dt.timezone(dt.timedelta(hours=1))  # heure de Douala et Yaoundé
DEPOT = "rickknd1/publication-revio"
MEDIAS = f"https://github.com/{DEPOT}/releases/download/medias/"
manque = [k for k in ("META_PAGE_TOKEN", "META_PAGE_ID", "META_IG_USER_ID") if not os.environ.get(k, "").strip()]
if manque:
    raise SystemExit("Secrets absents du dépôt : " + ", ".join(manque))
TOK, PAGE, IG = (os.environ[k].strip() for k in ("META_PAGE_TOKEN", "META_PAGE_ID", "META_IG_USER_ID"))


def appel(methode, url, data=None, headers=None, brut=None):
    if brut is None:
        data = dict(data or {}, access_token=TOK)
        if methode == "GET":
            url += "?" + urllib.parse.urlencode(data)
        else:
            brut = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=brut, method=methode, headers=headers or {})
    try:
        return json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        corps = e.read().decode("utf-8", "replace").replace(TOK, "***")
        try:
            j = json.loads(corps)
        except ValueError:
            j = {}
        err = j.get("error") or j.get("debug_info") or {}
        raise RuntimeError(f"Meta : {err.get('message') or corps[:200]} (code {err.get('code')}/{err.get('error_subcode')}, HTTP {e.code})")


def attendre(cid):
    """Attend que Meta ait fini de traiter un fichier."""
    for _ in range(60):
        s = appel("GET", f"{B}/{cid}", {"fields": "status_code,status"})
        if s.get("status_code") in (None, "FINISHED"):
            return
        if s["status_code"] in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Traitement Instagram : {s.get('status')}")
        time.sleep(10)
    raise RuntimeError("Traitement Instagram trop long")
