import streamlit as st
def update(progress, step, text): progress.progress(step / 10, text=f"Step {step}/10 — {text}")
