"use client";

import { FormEvent, useRef, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";

type Extraction = {
  intent: string;
  customer_name?: string | null;
  delivery_date?: string | null;
  amount?: number | null;
  product_name?: string | null;
  quantity?: number | null;
  unit?: string | null;
  items?: { product_name: string; quantity: number | null; unit: string | null; available_stock?: string | null }[];
  clarification_question?: string | null;
};

type AssistantResponse = {
  conversation_id: number;
  message_id: number;
  provider_mode: string;
  provider_label: string;
  reply: string;
  extraction: Extraction;
  requires_confirmation: boolean;
  clarification_required: boolean;
};

const samples = [
  "Tomorrow, send 20 kg of rice and 10 kg of onions to Raj.",
  "We received 50 new packets of milk today.",
  "Raj paid 2,000 rupees today.",
  "How much money do customers still owe me?",
  "Send 20 rice to Raj.",
  "Which products are running low, and how much money do customers owe me?",
  "कल राज को 20 किलो चावल भेजो",
];

export default function AssistantPage() {
  const { lang } = useAuth();
  const [text, setText] = useState("");
  const [messages, setMessages] = useState<{ role: string; content: string }[]>([]);
  const [latest, setLatest] = useState<AssistantResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [recording, setRecording] = useState(false);
  const mediaRef = useRef<MediaRecorder | null>(null);
  const chunks = useRef<Blob[]>([]);

  async function sendMessage(value: string) {
    setLoading(true);
    setError("");
    try {
      const result = await api<AssistantResponse>("/api/ai/message", {
        method: "POST",
        body: JSON.stringify({ text: value, conversation_id: latest?.conversation_id, language: lang }),
      });
      setMessages((prev) => [...prev, { role: "user", content: value }, { role: "assistant", content: result.reply }]);
      setLatest(result);
      setText("");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (text.trim()) await sendMessage(text.trim());
  }

  async function confirmAction() {
    if (!latest) return;
    setLoading(true);
    setError("");
    try {
      const result = await api<{ reply: string }>("/api/ai/confirm", {
        method: "POST",
        body: JSON.stringify({ conversation_id: latest.conversation_id, message_id: latest.message_id }),
      });
      setMessages((prev) => [...prev, { role: "assistant", content: result.reply }]);
      setLatest(null);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function uploadAudio(file: File) {
    setLoading(true);
    setError("");
    try {
      const form = new FormData();
      form.append("file", file);
      const result = await api<{ text: string; provider_label: string; transcription_available: boolean }>("/api/ai/transcribe", {
        method: "POST",
        body: form,
      });
      if (!result.transcription_available) {
        setError(result.provider_label);
        return;
      }
      await sendMessage(result.text);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function toggleRecord() {
    if (recording && mediaRef.current) {
      mediaRef.current.stop();
      setRecording(false);
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      setError("Microphone recording is not supported in this browser. Upload audio or type the message.");
      return;
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const recorder = new MediaRecorder(stream);
    chunks.current = [];
    recorder.ondataavailable = (event) => chunks.current.push(event.data);
    recorder.onstop = async () => {
      const blob = new Blob(chunks.current, { type: "audio/webm" });
      await uploadAudio(new File([blob], "recording.webm", { type: "audio/webm" }));
      stream.getTracks().forEach((track) => track.stop());
    };
    mediaRef.current = recorder;
    recorder.start();
    setRecording(true);
  }

  return (
    <AppShell>
      <PageHeader title="Shop assistant" lead="Speak or type a shop instruction. Important actions wait for your confirmation." />
      <div className="mt-4"><DemoBanner /></div>
      <div className="mt-4 flex flex-wrap gap-2">
        {samples.map((sample) => (
          <button key={sample} className="btn btn-secondary text-sm" onClick={() => sendMessage(sample)}>{sample}</button>
        ))}
      </div>
      <div className="card mt-4 min-h-[280px] p-4 md:p-5">
        {messages.length === 0 ? <p className="text-sm text-[var(--muted)]">No conversation yet. Try a sample instruction.</p> : null}
        <div className="space-y-3">
          {messages.map((message, index) => (
            <div key={index} className={`max-w-3xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${message.role === "user" ? "ml-auto bg-[#e8eef6]" : "bg-[#f6efe3]"}`}>
              {message.content}
            </div>
          ))}
        </div>
      </div>
      {latest ? (
        <div className="card mt-4 p-4 md:p-5">
          <p className="text-sm font-semibold">Structured extraction · {latest.provider_label}</p>
          <pre className="mt-2 overflow-auto rounded-2xl bg-[#122033] p-3 text-xs text-white">{JSON.stringify(latest.extraction, null, 2)}</pre>
          {latest.requires_confirmation ? (
            <div className="mt-3 flex flex-wrap gap-2">
              <button className="btn btn-primary" onClick={confirmAction} disabled={loading}>Confirm and save</button>
              <button className="btn btn-secondary" onClick={() => setLatest(null)}>Reject</button>
            </div>
          ) : null}
        </div>
      ) : null}
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      <form onSubmit={onSubmit} className="card mt-4 grid gap-3 p-4">
        <textarea className="textarea min-h-24" value={text} onChange={(e) => setText(e.target.value)} placeholder="Type a shop instruction in English, Hindi, or mixed language" />
        <div className="flex flex-wrap gap-2">
          <button className="btn btn-primary" disabled={loading}>{loading ? "Working..." : "Send"}</button>
          <button type="button" className="btn btn-secondary" onClick={toggleRecord}>{recording ? "Stop recording" : "Record voice"}</button>
          <label className="btn btn-secondary cursor-pointer">
            Upload audio
            <input type="file" accept="audio/*,.webm" className="hidden" onChange={(e) => e.target.files?.[0] && uploadAudio(e.target.files[0])} />
          </label>
        </div>
      </form>
    </AppShell>
  );
}
