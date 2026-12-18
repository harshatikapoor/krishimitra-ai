// Chat + voice for KrishiMitra AI.
// Uses the browser's built-in speech features (free). Support depends on the browser, device and language.
(function () {
  // T() is defined in base.html and translates known texts. This fallback keeps the chat working if it is missing.
  const tr = (typeof T === "function") ? T : (s => s);

  const box = document.getElementById("chatbox");
  const input = document.getElementById("msg");
  const form = document.getElementById("chatform");
  const status = document.getElementById("voicestatus");
  const mic = document.getElementById("mic");
  if (!box || !form) return;   // not on the chat page

  const lang = box.dataset.lang;
  const locale = {gu: "gu-IN", hi: "hi-IN", en: "en-IN"}[lang] || "en-IN";
  const LISTENING = tr("Listening…");
  let convId = box.dataset.conv || "";
  let speakReply = false;      // true only when the farmer used the microphone
  let busy = false;            // stops double-sending while waiting for the AI

  box.scrollTop = box.scrollHeight;

  // Show a message bubble. textContent is used so the text can never run as HTML.
  function addBubble(role, text) {
    const d = document.createElement("div");
    d.className = "bubble " + role;
    d.textContent = text;
    box.appendChild(d);
    box.scrollTop = box.scrollHeight;
    return d;
  }

  // Remove the "Ask anything about..." empty-state text when the first message is sent.
  function clearEmptyState() {
    const e = box.querySelector(".empty");
    if (e) e.remove();
  }

  // Read the answer aloud, but only if this device has a voice for the selected language.
  function speak(text) {
    if (!("speechSynthesis" in window)) {
      status.textContent = "Reading aloud is not supported in this browser.";
      return;
    }
    const prefix = locale.slice(0, 2);
    const hasVoice = speechSynthesis.getVoices().some(v => v.lang.toLowerCase().startsWith(prefix));
    if (!hasVoice) {
      status.textContent = "No voice for this language was found on this device, so the answer is shown as text only.";
      return;
    }
    const u = new SpeechSynthesisUtterance(text);
    u.lang = locale;
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  }

  // Send one question to the server and show the answer.
  async function send(text) {
    if (busy) return;
    busy = true;
    clearEmptyState();
    addBubble("user", text);
    input.value = "";
    const wait = addBubble("ai", "…");
    try {
      const analysisSelect = document.getElementById("analysis");
      const r = await fetch(form.dataset.url, {
        method: "POST",
        headers: {"Content-Type": "application/json", "X-CSRFToken": form.dataset.csrf},
        body: JSON.stringify({
          message: text,
          conversation_id: convId,
          analysis_id: analysisSelect ? analysisSelect.value : ""
        })
      });
      let j = {};
      try { j = await r.json(); } catch (e) { /* server sent a non-JSON error page */ }
      if (!r.ok) {
        wait.textContent = j.error || "Something went wrong. Please try again.";
        wait.classList.add("text-danger");
        return;
      }
      convId = j.conversation_id;
      wait.textContent = j.reply;
      if (speakReply) speak(j.reply);
    } catch (e) {
      wait.textContent = tr("No internet connection. Please try again.");
      wait.classList.add("text-danger");
    } finally {
      busy = false;
      speakReply = false;
    }
  }

  // Typed question
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    const t = input.value.trim();
    if (t) { speakReply = false; send(t); }
  });

  // Voice question
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (mic) {
    if (!SR) {
      mic.disabled = true;
      status.textContent = "Voice input needs Chrome or Edge. Please type your question.";
    } else {
      mic.addEventListener("click", function () {
        const rec = new SR();
        rec.lang = locale;
        rec.interimResults = false;
        status.textContent = LISTENING;
        rec.onresult = function (e) {
          status.textContent = "";
          speakReply = true;
          send(e.results[0][0].transcript);
        };
        rec.onerror = function (e) {
          status.textContent = (e.error === "language-not-supported")
            ? "This browser cannot recognise this language. Please type your question."
            : "Could not hear you (" + e.error + "). Try again or type.";
        };
        rec.onend = function () {
          if (status.textContent === LISTENING) status.textContent = "";
        };
        try { rec.start(); } catch (err) { status.textContent = "Microphone is busy. Try again."; }
      });
    }
  }

  // Some browsers load voices late. Calling getVoices() early helps speak() find them.
  if ("speechSynthesis" in window) speechSynthesis.getVoices();
})();