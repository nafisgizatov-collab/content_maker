#!/usr/bin/env python3
"""Local-only SpeechKit v3 MCP. No packages required."""
import base64, getpass, hashlib, io, json, os, subprocess, sys, tempfile, wave
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

URL = "https://tts.api.cloud.yandex.net/tts/v3/utteranceSynthesis"
HOME = (Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" and os.getenv("LOCALAPPDATA")
        else Path.home() / ".config") / "speechkit-codex"
KEYFILE = HOME / "api-key"
WIN_KEYFILE = HOME / "key.dpapi"

def windows_credential(value, *, protect):
    """Match the existing ConvertFrom-SecureString store. Use anonymous pipes only."""
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    code = """
    $ErrorActionPreference = 'Stop'
    [Console]::InputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
    $v = [Console]::In.ReadToEnd()
    """
    if protect:
        code += "[Console]::Write((ConvertTo-SecureString -String $v -AsPlainText -Force | ConvertFrom-SecureString))"
    else:
        code += "[Console]::Write([Net.NetworkCredential]::new('', (ConvertTo-SecureString -String $v)).Password)"
    try:
        proc = subprocess.run([str(shell), "-NoProfile", "-NonInteractive", "-Command", code],
                              input=value.encode(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              env={**os.environ, "PSModulePath": str(shell.parent / "Modules")},
                              creationflags=subprocess.CREATE_NO_WINDOW, timeout=15)
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.decode("utf-8-sig").strip()
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        pass
    raise ValueError("Хранилище SpeechKit недоступно. Проверьте профиль Windows.")

VOICES = ("filipp", "ermil")
PHRASE = "Привет, я из Яндекса!"
TOOL = {"name":"synthesize","description":"Synthesize a short Russian utterance via Yandex SpeechKit v3 (general). A new phrase/voice costs one request; repeats use cache. Returns local WAV path and duration.",
        "inputSchema":{"type":"object","properties":{"text":{"type":"string","minLength":1,"maxLength":250},"voice":{"type":"string","enum":list(VOICES),"default":"filipp"}},"required":["text"],"additionalProperties":False}}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def atomic(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def save_key(secret):
    secret = secret.strip()
    if not secret or any(ch.isspace() for ch in secret):
        sys.exit("Ключ не сохранён: пустой или содержит пробелы.")
    if os.name == "nt":
        encrypted = windows_credential(secret, protect=True)
        if windows_credential(encrypted, protect=False) != secret:
            sys.exit("Не удалось проверить сохранение ключа.")
        atomic(WIN_KEYFILE, encrypted.encode())
    else:
        atomic(KEYFILE, secret.encode())
    print("Ключ сохранён локально, вне проекта.")

def prompt_key_macos():
    if sys.platform != "darwin":
        sys.exit("Окно ввода доступно только на локальном iMac.")
    script = ('text returned of (display dialog "Вставьте секретный API-ключ Яндекс SpeechKit." '
              'default answer "" with title "Настройка SpeechKit" '
              'buttons {"Отмена", "Сохранить"} default button "Сохранить" '
              'cancel button "Отмена" with hidden answer giving up after 120)')
    try:
        result = subprocess.run(["/usr/bin/osascript", "-e", script],
                                capture_output=True, text=True, timeout=130)
    except (OSError, subprocess.TimeoutExpired):
        sys.exit("Окно ввода не открылось или истекло время ожидания. Ключ не сохранён.")
    if result.returncode or not result.stdout.strip():
        sys.exit("Ключ не введён или окно недоступно.")
    save_key(result.stdout)

def key():
    value = os.getenv("SPEECHKIT_API_KEY", "").strip()
    if not value and os.name == "nt" and WIN_KEYFILE.is_file():
        value = windows_credential(WIN_KEYFILE.read_text(encoding="utf-8-sig").strip(), protect=False)
    if not value and KEYFILE.is_file():
        value = KEYFILE.read_text().strip()
    if not value:
        raise ValueError("Нет ключа. Запусти speechkit_mcp.py --set-key в своём терминале.")
    return value

def wav_seconds(data):
    with wave.open(io.BytesIO(data), "rb") as f:
        frames = f.getnframes()
        if not frames or len(f.readframes(frames)) != frames * f.getsampwidth() * f.getnchannels():
            raise ValueError("WAV повреждён или пуст.")
        return round(frames / f.getframerate(), 3)

def chunks(body):
    decoder = json.JSONDecoder()
    body = body.decode("utf-8").lstrip()
    out = bytearray()
    while body:
        obj, end = decoder.raw_decode(body)
        body = body[end:].lstrip()
        if "error" in obj:
            raise ValueError("SpeechKit вернул ошибку синтеза.")
        chunk = obj.get("result", {}).get("audioChunk", {}).get("data")
        if chunk:
            out.extend(base64.b64decode(chunk, validate=True))
    return bytes(out)

def synthesize(text, voice="filipp"):
    if not isinstance(text, str) or not text.strip() or len(text) > 250 or voice not in VOICES:
        raise ValueError("Нужен текст до 250 символов и голос filipp или ermil.")
    payload = json.dumps({"model":"general","text":text,"hints":[{"voice":voice}]}, ensure_ascii=False).encode()
    file = HOME / "audio" / (voice + "-" + hashlib.sha256(payload).hexdigest()[:20] + ".wav")
    cached = file.is_file()
    if cached:
        data = file.read_bytes()
    else:
        req = Request(URL, data=payload, headers={"Authorization":"Api-Key " + key(),"Content-Type":"application/json"})
        try:
            with build_opener(NoRedirect()).open(req, timeout=25) as response:
                body = response.read(4 * 1024 * 1024 + 1)
        except HTTPError as err:
            hint = {400:" Проверь параметры запроса.",401:" Проверь секретную часть ключа.",
                    403:" Проверь роль ai.speechkit-tts.user, область ключа и биллинг.",
                    429:" Проверь квоты или баланс."}.get(err.code,"")
            raise ValueError(f"SpeechKit: HTTP {err.code}." + hint) from None
        except (URLError, TimeoutError):
            raise ValueError("Не удалось подключиться к SpeechKit.") from None
        if len(body) > 4 * 1024 * 1024:
            raise ValueError("Ответ SpeechKit слишком большой.")
        data = chunks(body)
    duration = wav_seconds(data)
    if not cached:
        atomic(file, data)
    return {"path":str(file),"seconds":duration,"voice":voice,"cached":cached}

def mcp():
    for line in sys.stdin:
        ident = None
        try:
            msg = json.loads(line)
            if "id" not in msg:
                continue
            ident, method = msg["id"], msg["method"]
            params = msg.get("params", {})
            if method == "initialize":
                version = params.get("protocolVersion")
                if version not in ("2024-11-05","2025-03-26","2025-06-18","2025-11-25"):
                    version = "2025-06-18"
                result = {"protocolVersion":version,"capabilities":{"tools":{}},"serverInfo":{"name":"speechkit","version":"1.0.0"}}
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools":[TOOL]}
            elif method == "tools/call" and params.get("name") == "synthesize":
                try:
                    output = synthesize(**params.get("arguments", {}))
                    result = {"content":[{"type":"text","text":json.dumps(output,ensure_ascii=False)}]}
                except Exception as err:
                    detail = str(err) if type(err) == ValueError and not isinstance(err, json.JSONDecodeError) else "Не удалось получить WAV."
                    result = {"content":[{"type":"text","text":detail}],"isError":True}
            else:
                print(json.dumps({"jsonrpc":"2.0","id":ident,"error":{"code":-32601,"message":"Method not found"}}),flush=True)
                continue
            print(json.dumps({"jsonrpc":"2.0","id":ident,"result":result},ensure_ascii=False),flush=True)
        except (KeyError, TypeError, ValueError):
            print(json.dumps({"jsonrpc":"2.0","id":ident,"error":{"code":-32600,"message":"Invalid request"}}),flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["--set-key"]:
        if not sys.stdin.isatty():
            sys.exit("Запусти команду в своём интерактивном терминале.")
        save_key(getpass.getpass("Секрет API-ключа SpeechKit (ввод скрыт): "))
    elif sys.argv[1:] == ["--prompt-key"]:
        prompt_key_macos()
    elif sys.argv[1:] == ["--check-key"]:
        try:
            present = bool(key())
        except (OSError, ValueError):
            present = False
        print("Ключ доступен." if present else "Ключ недоступен.")
        sys.exit(0 if present else 1)
    elif sys.argv[1:] == ["--test"]:
        try:
            print(json.dumps(synthesize(PHRASE), ensure_ascii=False))
        except (ValueError, wave.Error) as err:
            sys.exit(str(err))
    elif not sys.argv[1:]:
        mcp()
    else:
        sys.exit("Usage: speechkit_mcp.py [--prompt-key | --set-key | --check-key | --test]")
