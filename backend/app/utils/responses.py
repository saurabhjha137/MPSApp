from flask import jsonify


def success(data=None, message="OK", status=200, meta=None):
    payload = {"success": True, "message": message, "data": data}
    if meta is not None:
        payload["meta"] = meta
    return jsonify(payload), status


def error(message, status=400, details=None):
    payload = {"success": False, "message": message}
    if details is not None:
        payload["errors"] = details
    return jsonify(payload), status


def pagination_meta(page, per_page, total):
    pages = (total + per_page - 1) // per_page if per_page else 0
    return {"page": page, "per_page": per_page, "total": total, "pages": pages}

