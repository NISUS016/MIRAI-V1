# Project Context: AI Avatar Chatbot

This document details the complete setup process for the AI Avatar Chatbot project. It is intended for use with a planning AI to generate further instructions.

## Project Goal
The primary objective was to establish a complete and functional Python environment for an AI avatar project. This evolved from a CLI tool into a Pygame-based application, and is now **pivoting to a JavaScript-based frontend** to achieve higher visual fidelity and better UI flexibility.

---

## Phase 1: Core Environment Setup
*(Details of Python environment, LM Studio, and Kokoro TTS setup - preserved for backend context)*
...

---

## Phase 10: Pivot to JavaScript Frontend
**Objective:** Replace the Pygame-based GUI with a modern JavaScript frontend (React/Web-based) to overcome the limitations of Pygame's rendering and UI capabilities.

**Architecture:**
- **Backend:** Python (Flask/FastAPI) remains the engine for LM Studio integration and Kokoro TTS processing.
- **Frontend:** JavaScript/TypeScript (React/Next.js) will handle the high-fidelity visuals (Shaders/CSS Animations) and user interaction.
- **Communication:** WebSockets or REST API for real-time interaction.

---
*(Detailed history of Pygame development preserved in previous versions for reference)*