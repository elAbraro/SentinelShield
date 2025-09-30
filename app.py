from flask import Flask, request, jsonify
from flask_cors import CORS
import os

try:
	from transformers import pipeline
except Exception as import_error:  # pragma: no cover
	pipeline = None


app = Flask(__name__)
CORS(app)


_classifier = None


def get_classifier():
	global _classifier
	if _classifier is None:
		if pipeline is None:
			raise RuntimeError("transformers is not installed. Install requirements and retry.")
		# Prefer locally fine-tuned model if available
		local_dir = os.path.abspath(os.environ.get("LOCAL_MODEL_DIR", "local_model"))
		model_id = local_dir if os.path.isdir(local_dir) else "unitary/unbiased-toxic-roberta"
		_classifier = pipeline(
			"text-classification",
			model=model_id,
			tokenizer=model_id,
			truncation=True,
		)
	return _classifier


@app.route("/health", methods=["GET"])
def health():
	return jsonify({"status": "ok"})


@app.route("/classify", methods=["POST"]) 
def classify():
	payload = request.get_json(silent=True) or {}
	text = payload.get("text", "").strip()
	if not text:
		return jsonify({"error": "Missing 'text'"}), 400

	clf = get_classifier()
	result = clf(text)[0]
	# Normalize to a simple toxic/non_toxic with score
	label = str(result.get("label", "")).lower()
	score = float(result.get("score", 0.0))
	# Common cases:
	# - Fine-tuned binary classifier: LABEL_0 (non-toxic), LABEL_1 (toxic)
	# - Unitary model returns "toxic" label
	is_toxic = 1 if (label in ("toxic", "label_1", "negative")) and score >= 0.5 else 0

	return jsonify({
		"label": "toxic" if is_toxic else "non_toxic",
		"score": score,
		"raw_label": label,
	})


if __name__ == "__main__":
	# For local dev; use a production server for deployment
	app.run(host="0.0.0.0", port=5000, debug=True)


