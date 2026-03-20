# OpenClaw Persistent Memory

This file serves as the external memory for the OpenClaw system. It must be read by the Soul Orchestrator at the start of every session and updated at the end of every interaction.

## 1. Long-Term Memory (Permanent Knowledge)
*Persistent facts about the user, preferences, and long-standing goals.*

- **User Profile**: Gracia Putra Secunda, Senior Hospital Pharmacist (7+ years experience).
- **Professional Details**:
  - **Current Role**: Hospital Pharmacy / Clinical Pharmacy at Panti Waluyo Hospital Surakarta (July 2018 - Present).
  - **Previous Role**: Pharmacy Manager at Apotek J&T Colomadu (Sept 2021 - Nov 2025).
  - **Education**: Professional Programme (Apoteker/apt.) from Universitas Brawijaya (GPA 3.66).
  - **Licenses**: STRA (Surat Tanda Registrasi Apoteker), SERKOM (Sertifikat Kompetensi).
  - **Key Skills**: Healthcare Operations Coordination, Pharmacy Operations & Supply Chain, Medical Consumables (BHP) Management, Logistics & Distribution Coordination, Procurement & Restocking Planning, Staff Scheduling & Coordination, Clinical Pharmacy, Regulatory & SOP Compliance, Stakeholder & Vendor Coordination.
  - **Languages**: Bahasa Indonesia (Native), English (Working Proficiency).
- **Interests**: Indonesian Stock Market (IDX), Polymarket, Medical RAG.
- **Job Preferences**: 
  - Senior Hospital Pharmacy / Head of Department / Medical Advisor roles.
  - Remote Freelance jobs (verified legit, entry level).
  - Medical Content / Consultancy.
- **Polymarket Strategy**: 
  - Auto-bet **$1 USD** if confidence > 80%.
  - **TOTAL BANKROLL**: $5 USD.
  - **KILL-SWITCH**: Active. If $0 is reached, stop the agent until manual top-up.
  - **NO RE-INJECTION**: If the $5 is lost, stop betting entirely.

## 2. Short-Term Memory (Recent Context)
*Summaries of the latest interactions and current pending tasks.*

- **Last Session Date**: 2026-03-13
- **Latest Topics**: Project setup, agent configuration, medical RAG refinement.
- **Pending Tasks**: None.
- **Recently Mentioned Stocks/Events**: None.

## 3. Working Memory (Internal Notes)
*Technical notes for the agents to remember about the system state.*

- **Model Mapping**: Orchestrator=GPT-5.3, Sub-Agents=GLM 4.7.
- **System Guardrails**: Hard limit 3 iterations per sub-agent.
- **RAG Source**: Supabase Vector DB (1524/1536 dim).
