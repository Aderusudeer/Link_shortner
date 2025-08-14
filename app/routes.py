
import io
import re
import string
import random
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import qrcode
from flask import (
    Blueprint, current_app, render_template, request, redirect, url_for, flash, jsonify, abort, send_file
)
from sqlalchemy import select, desc
from app import db
from app.models import ShortURL

bp = Blueprint("routes", __name__)

def _is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and parsed.netloc != ""
    except Exception:
        return False

def _generate_code(length: int = 6) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choices(alphabet, k=length))

def _ensure_unique_code(custom: str | None = None) -> str:
    if custom:
        code = re.sub(r"[^a-zA-Z0-9-]", "", custom)  # allow alnum + hyphen
        if not code:
            raise ValueError("Custom alias results in an empty/invalid code.")
        exists = db.session.execute(select(ShortURL).filter_by(code=code)).scalar_one_or_none()
        if exists:
            raise ValueError("This custom alias is already taken. Please choose another.")
        return code

    # Random code
    for length in range(6, 10):  # attempt with increasing length
        for _ in range(5):
            code = _generate_code(length)
            exists = db.session.execute(select(ShortURL).filter_by(code=code)).scalar_one_or_none()
            if not exists:
                return code
    raise RuntimeError("Could not generate a unique code. Please try again.")

@bp.get("/")
def index():
    # Show recent 10 links
    recent = db.session.execute(
        select(ShortURL).order_by(desc(ShortURL.created_at)).limit(10)
    ).scalars().all()
    return render_template("index.html", recent=recent)

@bp.post("/shorten")
def shorten():
    original_url = request.form.get("original_url", "").strip()
    custom = request.form.get("custom_alias", "").strip() or None
    expiry_days = request.form.get("expiry_days", "").strip()

    if not _is_valid_url(original_url):
        flash("Please enter a valid http(s) URL.", "error")
        return redirect(url_for("routes.index"))

    expires_at = None
    if expiry_days:
        try:
            d = int(expiry_days)
            if d < 0 or d > 3650:
                raise ValueError
            expires_at = datetime.now(timezone.utc) + timedelta(days=d)
        except ValueError:
            flash("Expiry must be a number between 0 and 3650.", "error")
            return redirect(url_for("routes.index"))

    try:
        code = _ensure_unique_code(custom)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("routes.index"))

    su = ShortURL(
        code=code,
        original_url=original_url,
        expires_at=expires_at,
        creator_ip=request.headers.get("X-Forwarded-For", request.remote_addr),
        user_agent=request.headers.get("User-Agent", "")[:256]
    )
    db.session.add(su)
    db.session.commit()

    short_url = url_for("routes.follow", code=code, _external=True, _scheme=current_app.config.get("PREFERRED_URL_SCHEME","http"))
    flash(f"Short URL created: {short_url}", "success")
    return redirect(url_for("routes.index", new=code))

@bp.post("/api/shorten")
def api_shorten():
    data = request.get_json(silent=True) or {}
    original_url = (data.get("url") or data.get("original_url") or "").strip()
    custom = (data.get("custom_alias") or "").strip() or None
    expiry_days = data.get("expiry_days")

    if not _is_valid_url(original_url):
        return jsonify({"error": "Invalid URL"}), 400

    expires_at = None
    if expiry_days is not None:
        try:
            d = int(expiry_days)
            if d < 0 or d > 3650:
                raise ValueError
            expires_at = datetime.now(timezone.utc) + timedelta(days=d)
        except ValueError:
            return jsonify({"error": "expiry_days must be 0..3650"}), 400

    try:
        code = _ensure_unique_code(custom)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    su = ShortURL(
        code=code,
        original_url=original_url,
        expires_at=expires_at,
        creator_ip=request.headers.get("X-Forwarded-For", request.remote_addr),
        user_agent=request.headers.get("User-Agent", "")[:256]
    )
    db.session.add(su)
    db.session.commit()

    short_url = url_for("routes.follow", code=code, _external=True, _scheme=current_app.config.get("PREFERRED_URL_SCHEME","http"))
    return jsonify({"code": code, "short_url": short_url}), 201

@bp.get("/<code>")
def follow(code: str):
    su = db.session.execute(select(ShortURL).filter_by(code=code)).scalar_one_or_none()
    if not su:
        return render_template("404.html"), 404
    if su.is_expired:
        flash("This link has expired.", "error")
        return render_template("expired.html", item=su), 410
    su.clicks += 1
    su.last_accessed = datetime.now(timezone.utc)
    db.session.commit()
    return redirect(su.original_url, code=302)

@bp.get("/stats/<code>")
def stats(code: str):
    su = db.session.execute(select(ShortURL).filter_by(code=code)).scalar_one_or_none()
    if not su:
        abort(404)
    short_url = url_for("routes.follow", code=code, _external=True, _scheme=current_app.config.get("PREFERRED_URL_SCHEME","http"))
    return render_template("stats.html", item=su, short_url=short_url)

@bp.get("/qr/<code>.png")
def qr(code: str):
    su = db.session.execute(select(ShortURL).filter_by(code=code)).scalar_one_or_none()
    if not su:
        abort(404)
    short_url = url_for("routes.follow", code=code, _external=True, _scheme=current_app.config.get("PREFERRED_URL_SCHEME","http"))
    img = qrcode.make(short_url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")
