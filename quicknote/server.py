"""速记 QuickNote — Flask Web 服务"""

import io
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from .database import init_db
from .repository import create_note, get_note_by_id, search_notes, delete_note, get_all_tags
from .tag_extractor import extract_tags
from .image_store import save_image, get_image_path, IMAGES_DIR

# Flask 应用，static 指向项目根 static/
BASE_DIR = Path(__file__).resolve().parent.parent
app = Flask(__name__, static_folder=str(BASE_DIR / "static"), static_url_path="/static")
CORS(app)


@app.route("/api/notes", methods=["POST"])
def api_create_note():
    data = request.get_json(force=True) or {}
    content = data.get("content", "").strip()
    if not content:
        return jsonify({"error": "content is required"}), 400

    tag_names = data.get("tags") or extract_tags(content)
    image_filenames = data.get("images")

    note = create_note(content, tag_names=tag_names, image_filenames=image_filenames)
    return jsonify(note.to_dict()), 201


@app.route("/api/notes", methods=["GET"])
def api_search_notes():
    q = request.args.get("q")
    tag = request.args.get("tag")
    date_from = request.args.get("from")
    date_to = request.args.get("to")
    limit = int(request.args.get("limit", 20))
    offset = int(request.args.get("offset", 0))

    notes = search_notes(
        query=q, tag_name=tag,
        date_from=date_from, date_to=date_to,
        limit=limit, offset=offset,
    )
    return jsonify([n.to_dict() for n in notes])


@app.route("/api/notes/<int:note_id>", methods=["GET"])
def api_get_note(note_id):
    note = get_note_by_id(note_id)
    if not note:
        return jsonify({"error": "not found"}), 404
    return jsonify(note.to_dict())


@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def api_delete_note(note_id):
    ok = delete_note(note_id)
    if not ok:
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})


@app.route("/api/tags", methods=["GET"])
def api_get_tags():
    tags = get_all_tags()
    return jsonify([{"id": t.id, "name": t.name} for t in tags])


@app.route("/api/images/upload", methods=["POST"])
def api_upload_image():
    if "file" not in request.files:
        return jsonify({"error": "no file"}), 400

    f = request.files["file"]
    data = f.read()
    if len(data) == 0:
        return jsonify({"error": "empty file"}), 400

    meta = save_image(data, original_name=f.filename or "", mime_type=f.mimetype or "image/png")
    return jsonify(meta), 201


@app.route("/api/images/<path:filename>")
def api_get_image(filename):
    full_path = get_image_path(filename)
    if not full_path.exists():
        return jsonify({"error": "image not found"}), 404
    return send_from_directory(str(full_path.parent), full_path.name)


# ═══════════════════════════════════════════
#  前端页面路由
# ═══════════════════════════════════════════

@app.route("/panel/")
def serve_panel():
    return send_from_directory(str(BASE_DIR / "static/panel"), "index.html")


@app.route("/manager/")
def serve_manager():
    return send_from_directory(str(BASE_DIR / "static/manager"), "index.html")


@app.route("/")
def serve_index():
    return send_from_directory(str(BASE_DIR / "static/panel"), "index.html")


def run_server(host: str = "127.0.0.1", port: int = 8765, debug: bool = False):
    init_db()
    print(f"  速记 QuickNote 已启动 → http://{host}:{port}")
    app.run(host=host, port=port, debug=debug, use_reloader=False)
