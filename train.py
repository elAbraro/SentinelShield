import os
import argparse
import pandas as pd
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
from sklearn.model_selection import train_test_split
import numpy as np


def load_data(csv_path: str):
	# Expect columns: 'tweet' (text), 'class' (0=hate,1=offensive,2=neither)
	df = pd.read_csv(csv_path)
	if "tweet" not in df.columns or "class" not in df.columns:
		raise ValueError("CSV must contain 'tweet' and 'class' columns")
	# Map to binary: toxic = 1 if class in {0,1}; non_toxic = 0 if class == 2
	df = df[["tweet", "class"]].dropna()
	df["label"] = (df["class"].astype(int).isin([0, 1])).astype(int)
	df = df.rename(columns={"tweet": "text"})
	return df[["text", "label"]]


def tokenize_function(examples, tokenizer):
	return tokenizer(examples["text"], truncation=True, padding=False)


def compute_metrics(eval_pred):
	from sklearn.metrics import accuracy_score, f1_score
	logits, labels = eval_pred
	preds = np.argmax(logits, axis=-1)
	return {
		"accuracy": float(accuracy_score(labels, preds)),
		"f1": float(f1_score(labels, preds)),
	}


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--csv", default="output.csv", help="Path to CSV with 'tweet' and 'class'")
	parser.add_argument("--model", default="distilroberta-base", help="Base model name or path")
	parser.add_argument("--out", default="local_model", help="Output dir to save the fine-tuned model")
	parser.add_argument("--epochs", type=float, default=1.0)
	parser.add_argument("--batch", type=int, default=8)
	args = parser.parse_args()

	df = load_data(args.csv)
	train_df, val_df = train_test_split(df, test_size=0.1, random_state=42, stratify=df["label"])

	ds_train = Dataset.from_pandas(train_df.reset_index(drop=True))
	ds_val = Dataset.from_pandas(val_df.reset_index(drop=True))

	tokenizer = AutoTokenizer.from_pretrained(args.model)
	model = AutoModelForSequenceClassification.from_pretrained(args.model, num_labels=2)

	ds_train_tok = ds_train.map(lambda x: tokenize_function(x, tokenizer), batched=True, remove_columns=["text"]) 
	ds_val_tok = ds_val.map(lambda x: tokenize_function(x, tokenizer), batched=True, remove_columns=["text"]) 

	args_train = TrainingArguments(
		output_dir="./runs",
		evaluation_strategy="steps",
		save_strategy="epoch",
		logging_steps=50,
		num_train_epochs=args.epochs,
		per_device_train_batch_size=args.batch,
		per_device_eval_batch_size=args.batch,
		load_best_model_at_end=False,
		metric_for_best_model="f1",
		report_to=[],
	)

	trainer = Trainer(
		model=model,
		args=args_train,
		train_dataset=ds_train_tok,
		eval_dataset=ds_val_tok,
		tokenizer=tokenizer,
		compute_metrics=compute_metrics,
	)

	trainer.train()

	os.makedirs(args.out, exist_ok=True)
	trainer.model.save_pretrained(args.out)
	tokenizer.save_pretrained(args.out)
	print(f"Saved fine-tuned model to: {args.out}")


if __name__ == "__main__":
	main()
