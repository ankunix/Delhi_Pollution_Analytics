import requests
import streamlit as st
import pandas as pd

class AIEngine:
    """Base class for AI engines."""
    def generate_summary(self, df: pd.DataFrame) -> str:
        raise NotImplementedError

    def chat(self, user_input: str, history: list) -> str:
        raise NotImplementedError

class HuggingFaceAPI(AIEngine):
    """AI engine that uses the Hugging Face Inference API."""
    def __init__(self, api_token: str):
        if not api_token:
            raise ValueError("Hugging Face API token is required.")
        self.api_token = api_token
        self.headers = {"Authorization": f"Bearer {self.api_token}"}

    def _query_api(self, model_url: str, payload: dict) -> dict:
        response = requests.post(model_url, headers=self.headers, json=payload)
        if response.status_code != 200:
            raise Exception(f"API request failed with status code {response.status_code}: {response.text}")
        return response.json()

    def generate_summary(self, df: pd.DataFrame) -> str:
        model_url = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
        text_to_summarize = f"""
        Summarize the following air pollution data for a general audience.
        Focus on the key trends and the most important pollutants.

        Data Description:
        {df.describe().to_string()}

        The data covers the period from {df['sampling_date'].min().year} to {df['sampling_date'].max().year}.
        """

        payload = {
            "inputs": text_to_summarize,
            "parameters": {"max_length": 150, "min_length": 30}
        }

        try:
            summary_json = self._query_api(model_url, payload)
            return summary_json[0].get('summary_text', "Summary could not be generated.")
        except Exception as e:
            return f"Error generating summary: {e}"

    def chat(self, user_input: str, history: list) -> str:
        model_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"

        # The history format for DialoGPT is a flat list of strings
        past_user_inputs = [item['user'] for item in history]
        generated_responses = [item['bot'] for item in history]

        payload = {
            "inputs": {
                "past_user_inputs": past_user_inputs,
                "generated_responses": generated_responses,
                "text": user_input,
            },
            "parameters": {"max_length": 100}
        }

        try:
            chat_json = self._query_api(model_url, payload)
            return chat_json.get('generated_text', "I'm sorry, I don't have an answer for that.")
        except Exception as e:
            return f"Error in chat: {e}"

def get_ai_engine() -> AIEngine:
    """
    Factory function to get the AI engine.
    For now, it only returns the HuggingFaceAPI engine.
    This can be extended to support other engines.
    """
    try:
        api_token = st.secrets["HUGGINGFACE_API_TOKEN"]
        return HuggingFaceAPI(api_token=api_token)
    except FileNotFoundError:
        st.error("Hugging Face API token not found. Please add it to your Streamlit secrets.")
        return None
    except Exception as e:
        st.error(f"Error initializing AI engine: {e}")
        return None
