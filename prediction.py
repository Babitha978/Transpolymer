import streamlit as st
import torch
import joblib
import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from transformers import AutoTokenizer, AutoModel
import os

# Load ChemBERTa model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
chemberta_model = AutoModel.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
chemberta_model.to(device)
chemberta_model.eval()

# Load models
model_dir = "saved_model"
model_paths = [os.path.join(model_dir, f) for f in os.listdir(model_dir) if f.endswith(".pkl") and "scaler" not in f]
models = [joblib.load(p) for p in model_paths]

# Load input and target scalers
input_scaler_path = os.path.join(model_dir, "scaler.pkl")
input_scaler = joblib.load(input_scaler_path) if os.path.exists(input_scaler_path) else None

target_scaler_path = os.path.join(model_dir, "target_scaler.pkl")
target_scaler = joblib.load(target_scaler_path) if os.path.exists(target_scaler_path) else None

# Properties
PROPERTY_NAMES = ["Tensile Strength", "Ionization Energy", "Electron Affinity", "logP", "Refractive Index", "Molecular Weight"]

def smiles_to_fingerprint(smiles, radius=2, nBits=2048):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return np.array(AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits))

def smiles_to_chemberta_embedding(smiles):
    inputs = tokenizer(smiles, return_tensors="pt", padding=True, truncation=True).to(device)
    with torch.no_grad():
        outputs = chemberta_model(**inputs)
        return outputs.last_hidden_state[:, 0, :].squeeze().cpu().numpy()

def create_features(smiles):
    fp = smiles_to_fingerprint(smiles)
    if fp is None:
        return None
    emb = smiles_to_chemberta_embedding(smiles)
    return np.concatenate([fp, emb])

# Streamlit UI
st.title("TransPolymer Property Predictor")
user_input = st.text_input("Enter SMILES:")

if st.button("Predict"):
    if not user_input.strip():
        st.error("Please enter a valid SMILES string.")
    else:
        features = create_features(user_input)
        if features is None:
            st.error("Invalid SMILES format.")
        else:
            if input_scaler:
                features = input_scaler.transform([features])
            else:
                features = [features]

            raw_preds = np.mean([model.predict(features) for model in models], axis=0).flatten()

            if target_scaler:
                predictions = target_scaler.inverse_transform([raw_preds])[0]
            else:
                predictions = raw_preds

            result_df = pd.DataFrame([predictions], columns=PROPERTY_NAMES)
            result_df.insert(0, "SMILES", user_input)

            st.success("Predicted Properties:")
            st.dataframe(result_df.style.format(precision=4))

            # Optional: save to CSV
            history_path = "prediction_history.csv"
            if os.path.exists(history_path):
                existing = pd.read_csv(history_path)
                result_df = pd.concat([existing, result_df], ignore_index=True)
            result_df.to_csv(history_path, index=False)