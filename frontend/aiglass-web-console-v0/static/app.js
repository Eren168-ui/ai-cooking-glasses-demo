const els = {
  modeBadge: document.querySelector("#modeBadge"),
  connectionBadge: document.querySelector("#connectionBadge"),
  runId: document.querySelector("#runId"),
  currentStep: document.querySelector("#currentStep"),
  modeSelect: document.querySelector("#modeSelect"),
  targetInput: document.querySelector("#targetInput"),
  doneFlag: document.querySelector("#doneFlag"),
  manualNote: document.querySelector("#manualNote"),
  autoModel: document.querySelector("#autoModel"),
  imageSource: document.querySelector("#imageSource"),
  imagePreview: document.querySelector("#imagePreview"),
  imageInput: document.querySelector("#imageInput"),
  stepsList: document.querySelector("#stepsList"),
  eventsList: document.querySelector("#eventsList"),
  eventCount: document.querySelector("#eventCount"),
  summaryPreview: document.querySelector("#summaryPreview"),
  runsList: document.querySelector("#runsList"),
  storyList: document.querySelector("#storyList"),
  audiencePitch: document.querySelector("#audiencePitch"),
  testVideo: document.querySelector("#testVideo"),
  videoEmpty: document.querySelector("#videoEmpty"),
  videoTitle: document.querySelector("#videoTitle"),
  videoUrl: document.querySelector("#videoUrl"),
  videoNotes: document.querySelector("#videoNotes"),
  videoFileInput: document.querySelector("#videoFileInput"),
  videoSourceBadge: document.querySelector("#videoSourceBadge"),
  hardwareStatus: document.querySelector("#hardwareStatus"),
  hardwareChecklist: document.querySelector("#hardwareChecklist"),
  realAgentBadge: document.querySelector("#realAgentBadge"),
  realPhaseBadge: document.querySelector("#realPhaseBadge"),
  realRunBadge: document.querySelector("#realRunBadge"),
  nextActionBox: document.querySelector("#nextActionBox"),
  realModelBox: document.querySelector("#realModelBox"),
  realErrorBox: document.querySelector("#realErrorBox"),
  realCaptureBadge: document.querySelector("#realCaptureBadge"),
  realCapturePreview: document.querySelector("#realCapturePreview"),
};

let currentState = null;

const eventLabels = {
  run_started: "开始演示",
  mode_changed: "切换演示方式",
  replay_image_loaded: "加载演示画面",
  manual_confirm: "人工确认",
  step_sent: "切换步骤",
  button_simulated: "模拟确认键",
  demo_done: "结束演示",
  summary_saved: "保存记录",
  reset: "重置",
  proxy_error: "真机连接失败",
  video_source_set: "记录视频素材",
  hardware_event: "硬件事件",
};

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: options.body instanceof FormData ? undefined : { "Content-Type": "application/json" },
    ...options,
  });
  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) {
    const message = body && body.message ? body.message : `HTTP ${response.status}`;
    throw new Error(message);
  }
  return body;
}

function renderState(state) {
  currentState = state;
  els.modeBadge.textContent = state.mode_labels[state.mode] || state.mode;
  els.modeBadge.className = `badge mode-${state.mode}`;
  els.connectionBadge.textContent = state.status_labels[state.connection_status] || state.connection_status;
  if (state.real_backend_phase) {
    els.connectionBadge.textContent = `${els.connectionBadge.textContent} / 8790: ${state.real_backend_phase}`;
  }
  els.runId.textContent = state.run_id || "未开始";
  const activeStep = state.kitchen_steps[state.current_step_index];
  els.currentStep.textContent = activeStep ? `当前步骤：${activeStep.label}` : "当前步骤：未开始";
  els.modeSelect.value = state.mode;
  els.targetInput.value = state.target;
  els.doneFlag.textContent = state.demo_done_received ? "演示已结束" : "演示未结束";
  els.doneFlag.className = state.demo_done_received ? "pill ok-pill" : "pill";
  els.autoModel.textContent = state.auto_model_message;
  if (state.vision_mode || state.vision_error) {
    els.autoModel.textContent = `模型状态：${state.vision_mode || "未识别"}${state.vision_model ? " / " + state.vision_model : ""}${state.vision_error ? " / " + state.vision_error : ""}`;
  }
  els.imageSource.textContent = imageSourceLabel(state.image_source);
  renderVideoSource(state);
  renderHardwareChecklist(state);
  renderRealDemo(state);
  els.audiencePitch.textContent = state.audience_pitch;
  renderStory(state.demo_story || []);
  renderSteps(state);
  renderImage(state);
}

function imageSourceLabel(source) {
  if (source === "uploaded_replay") return "用户上传的演示画面";
  if (source === "sample") return "内置演示样例";
  if (source === "glasses_capture") return "眼镜真实画面";
  return "暂无画面";
}

function renderVideoSource(state) {
  const source = state.video_source || {};
  if (!source.kind || source.kind === "none") {
    els.videoSourceBadge.textContent = "未选择视频";
    return;
  }
  els.videoSourceBadge.textContent = source.title || source.url || "已记录视频";
  if (source.url && !els.videoUrl.value) {
    els.videoUrl.value = source.url;
  }
  if (source.title && !els.videoTitle.value) {
    els.videoTitle.value = source.title;
  }
  if (source.notes && !els.videoNotes.value) {
    els.videoNotes.value = source.notes;
  }
}

function renderHardwareChecklist(state) {
  const items = state.hardware_checklist || [];
  els.hardwareChecklist.innerHTML = "";
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = item.done ? "hardware-item done" : "hardware-item";
    row.innerHTML = `<span>${item.done ? "已完成" : "未完成"}</span><strong>${item.label}</strong>`;
    els.hardwareChecklist.appendChild(row);
  });
  els.hardwareStatus.textContent = state.hardware_interaction_verified
    ? "视频真机交互已通过"
    : "未完成硬件验收";
  els.hardwareStatus.className = state.hardware_interaction_verified ? "pill ok-pill" : "pill danger-pill";
}

function renderStory(items) {
  els.storyList.innerHTML = "";
  items.forEach((item, index) => {
    const div = document.createElement("div");
    div.className = "story-step";
    div.innerHTML = `<span>${index + 1}</span><strong>${item}</strong>`;
    els.storyList.appendChild(div);
  });
}

function renderSteps(state) {
  els.stepsList.innerHTML = "";
  state.kitchen_steps.forEach((step, index) => {
    const button = document.createElement("button");
    button.className = index === state.current_step_index ? "step active" : "step";
    const meta = [step.amount, step.heat, step.timer].filter(Boolean).join(" · ");
    button.innerHTML = `
      <strong>${index + 1}. ${step.label}</strong>
      <span>${step.prompt}</span>
      <em>${meta}</em>
      <small>眼镜主要看：${step.what_glasses_checks}</small>
      <small class="step-warning">${step.warning}</small>
    `;
    button.addEventListener("click", async () => {
      await api("/api/send_step", { method: "POST", body: JSON.stringify({ step: step.id }) });
      await refresh();
    });
    els.stepsList.appendChild(button);
  });
}

function renderImage(state) {
  if (!state.run_id || !state.image) {
    els.imagePreview.innerHTML = "<span>尚未加载图片</span>";
    return;
  }
  const src = `/api/runs/${encodeURIComponent(state.run_id)}/image?t=${Date.now()}`;
  els.imagePreview.innerHTML = `<img src="${src}" alt="replay preview">`;
}

function renderEvents(events) {
  els.eventCount.textContent = `${events.length} 条记录`;
  els.eventsList.innerHTML = "";
  if (!events.length) {
    els.eventsList.innerHTML = "<li>暂无事件</li>";
    return;
  }
  events.slice().reverse().forEach((event) => {
    const li = document.createElement("li");
    const eventType = event.type || event.event || "event";
    const eventTime = event.at || event.time || "";
    const eventMessage = event.message || event.text || event.path || event.file || JSON.stringify(event);
    li.innerHTML = `<time>${eventTime}</time><strong>${eventLabels[eventType] || eventType}</strong><span>${eventMessage}</span>`;
    els.eventsList.appendChild(li);
  });
}

function renderRealDemo(state) {
  if (!els.realAgentBadge) return;
  const phase = state.real_backend_phase || "UNKNOWN";
  const connected = Boolean(state.real_backend_agent_connected);
  els.realAgentBadge.textContent = connected ? "眼镜已连接" : "眼镜未连接";
  els.realAgentBadge.className = connected ? "pill ok-pill" : "pill danger-pill";
  els.realPhaseBadge.textContent = `8790: ${phase}`;
  els.realRunBadge.textContent = state.run_id ? `run: ${state.run_id}` : "run: 未开始";

  let next = "先确认眼镜对准做菜视频画面，然后点击“一键倒计时自动拍照识别”。";
  if (!connected) {
    next = "眼镜 agentd 未连接。先重连眼镜，再开始 Demo。";
  } else if (phase === "CAPTURING") {
    next = "眼镜正在拍照，请等待照片回传。";
  } else if (phase === "RECOGNITION_PENDING") {
    next = "照片已回传。请点击“2. 调用千问识别”。";
  } else if (phase && phase.includes("DISPLAY")) {
    next = "千问识别通过，正在让眼镜显示 HUD。请看眼镜屏幕。";
  } else if (phase && phase.includes("SPEAK")) {
    next = "眼镜正在播报 TTS。请听眼镜声音。";
  } else if (phase && phase.includes("WAIT_BUTTON")) {
    next = "请按眼镜实体键推进下一步。";
  } else if (phase === "DEMO_DONE") {
    next = "DEMO_DONE 已收到。可以保存测试记录。";
  } else if (state.vision_error) {
    next = "模型拒绝当前照片。请让眼镜对准番茄/鸡蛋后重新开始真机拍照。";
  }
  if (state.auto_demo_running || state.auto_demo_message) {
    next = state.auto_demo_message;
  }
  els.nextActionBox.textContent = next;

  const model = state.vision_model || "未调用";
  const mode = state.vision_mode || "未开始";
  const detected = state.detected_step ? ` / 步骤：${state.detected_step}` : "";
  const source = state.source_type ? ` / 来源：${state.source_type}` : "";
  const confidence = state.confidence !== null && state.confidence !== undefined ? ` / 置信度：${state.confidence}` : "";
  els.realModelBox.textContent = `模型状态：${mode} / ${model}${source}${detected}${confidence}`;
  if (state.vision_error) {
    els.realErrorBox.hidden = false;
    els.realErrorBox.textContent = state.vision_error;
  } else {
    els.realErrorBox.hidden = true;
    els.realErrorBox.textContent = "";
  }

  if (state.real_backend_capture_file || state.image_source === "glasses_capture") {
    els.realCaptureBadge.textContent = "已收到照片";
    els.realCaptureBadge.className = "pill ok-pill";
    els.realCapturePreview.innerHTML = `<img src="/api/real/capture?t=${Date.now()}" alt="real glasses capture">`;
  } else {
    els.realCaptureBadge.textContent = "暂无照片";
    els.realCaptureBadge.className = "pill";
    els.realCapturePreview.innerHTML = "<span>开始真机拍照后，这里会显示眼镜回传图片</span>";
  }
}

function renderRuns(runs) {
  els.runsList.innerHTML = "";
  if (!runs.length) {
    els.runsList.innerHTML = "<p>暂无已保存记录。</p>";
    return;
  }
  runs.forEach((run) => {
    const item = document.createElement("button");
    item.className = "run-item";
    item.innerHTML = `<strong>${run.run_id}</strong><span>${modeText(run.demo_mode)} · ${conclusionText(run.final_conclusion)}</span>`;
    item.addEventListener("click", async () => {
      const body = await api(`/api/runs/${encodeURIComponent(run.run_id)}/summary`);
      els.summaryPreview.textContent = body.summary_markdown;
    });
    els.runsList.appendChild(item);
  });
}

function modeText(mode) {
  if (mode === "offline") return "离线演示";
  if (mode === "replay") return "素材演示";
  if (mode === "hardware_video") return "视频真机测试";
  if (mode === "proxy") return "真机连接演示";
  return "未知演示";
}

function conclusionText(conclusion) {
  if (!conclusion) return "未保存结论";
  if (conclusion.includes("VIDEO_TEST_VERIFIED")) return "戴眼镜看视频的硬件交互已验证，不等于真实做菜验收";
  if (conclusion.includes("VIDEO_INCOMPLETE")) return "视频真机测试未完成硬件证据";
  if (conclusion.includes("OFFLINE")) return "仅离线演示，不能当真机成功";
  if (conclusion.includes("PROXY")) return "只连接后台，未完成真机验收";
  return conclusion;
}

function formatSummary(summary) {
  const step = currentState && currentState.kitchen_steps.find((item) => item.id === summary.current_step);
  return [
    `演示编号：${summary.run_id}`,
    `演示方式：${modeText(summary.demo_mode)}`,
    `当前结论：${conclusionText(summary.final_conclusion)}`,
    `是否可当作眼镜真机成功：否`,
    `当前步骤：${step ? step.label : "未记录"}`,
    `测试视频：${summary.video_source && (summary.video_source.title || summary.video_source.url) ? summary.video_source.title || summary.video_source.url : "未记录"}`,
    `图片来源：${imageSourceLabel(summary.image_source)}`,
    `是否来自眼镜真机画面：${summary.is_real_glasses_capture ? "是" : "否"}`,
    `真实链路是否回传图片/视频帧：${summary.websocket_binary_received ? "是" : "否"}`,
    `眼镜 HUD 是否显示：${summary.hud_seen_by_user ? "是" : "否"}`,
    `眼镜 TTS 是否播报：${summary.tts_heard_by_user ? "是" : "否"}`,
    `实体键是否参与主流程：${summary.physical_button_used ? "是" : "否"}`,
    `视频真机交互是否通过：${summary.hardware_interaction_verified ? "是" : "否"}`,
    `是否是真实厨房做菜验收：${summary.not_real_kitchen_cooking_demo ? "否，这是看视频测试" : "未记录"}`,
    `是否用了模拟确认键：${summary.simulated_button_ok ? "是" : "否"}`,
    `是否完成演示流程：${summary.demo_done_received ? "是" : "否"}`,
    "",
    summary.hardware_interaction_verified
      ? "说明：这份记录证明戴眼镜看视频时完成了硬件交互测试，但还不等于真实厨房做菜验收。"
      : "说明：硬件证据不完整，不能证明眼镜真机交互成功。",
  ].join("\n");
}

async function refresh() {
  let stateBody;
  if (currentState && currentState.mode === "hardware_video") {
    try {
      stateBody = await api("/api/real/state");
    } catch (err) {
      stateBody = await api("/api/state");
    }
  } else {
    stateBody = await api("/api/state");
  }
  renderState(stateBody.state);
  let eventsBody = await api("/api/events");
  if (stateBody.state.mode === "hardware_video") {
    try {
      eventsBody = await api("/api/real/events");
    } catch (err) {
      eventsBody = await api("/api/events");
    }
  }
  renderEvents(eventsBody.events);
  const runsBody = await api("/api/runs");
  renderRuns(runsBody.runs);
}

async function handle(action) {
  try {
    await action();
    await refresh();
  } catch (err) {
    alert(err.message);
  }
}

document.querySelector("#refreshBtn").addEventListener("click", () => handle(refresh));

document.querySelector("#topRefreshBtn").addEventListener("click", () => handle(refresh));

document.querySelector("#topAutoBtn").addEventListener("click", () =>
  handle(() =>
    api("/api/real/auto_demo", {
      method: "POST",
      body: JSON.stringify({ delay_seconds: 8 }),
    })
  )
);

document.querySelector("#topStartBtn").addEventListener("click", () =>
  handle(() => api("/api/real/start_demo", { method: "POST", body: JSON.stringify({}) }))
);

document.querySelector("#topConfirmBtn").addEventListener("click", () =>
  handle(() =>
    api("/api/real/manual_confirm", {
      method: "POST",
      body: JSON.stringify({ value: true, note: els.manualNote.value }),
    })
  )
);

document.querySelector("#ttsBootBtn").addEventListener("click", () =>
  handle(() => api("/api/v1/glasses/tts/boot_sequence", { method: "POST", body: JSON.stringify({}) }))
);

document.querySelector("#ttsSaltBtn").addEventListener("click", () =>
  handle(() => api("/api/v1/glasses/tts", { method: "POST", body: JSON.stringify({ event_key: "object.salt.left" }) }))
);

document.querySelector("#ttsBurnBtn").addEventListener("click", () =>
  handle(() =>
    api("/api/v1/backlog/safety_check", {
      method: "POST",
      body: JSON.stringify({ elapsed_seconds: 180, visual_signals: ["锅底发干"], speak: true }),
    })
  )
);

document.querySelector("#applyModeBtn").addEventListener("click", () =>
  handle(() =>
    api("/api/mode", {
      method: "POST",
      body: JSON.stringify({ mode: els.modeSelect.value, target: els.targetInput.value }),
    })
  )
);

document.querySelector("#startBtn").addEventListener("click", () =>
  handle(() =>
    api(currentState && currentState.mode === "hardware_video" ? "/api/real/start_demo" : "/api/start_demo", {
      method: "POST",
      body: JSON.stringify({}),
    })
  )
);

document.querySelector("#manualBtn").addEventListener("click", () =>
  handle(() =>
    api(currentState && currentState.mode === "hardware_video" ? "/api/real/manual_confirm" : "/api/manual_confirm", {
      method: "POST",
      body: JSON.stringify({ value: true, note: els.manualNote.value }),
    })
  )
);

document.querySelector("#buttonOkBtn").addEventListener("click", () =>
  handle(() => api("/api/simulate_button", { method: "POST", body: JSON.stringify({ button: "BUTTON_OK" }) }))
);

document.querySelector("#demoDoneBtn").addEventListener("click", () =>
  handle(() =>
    api(currentState && currentState.mode === "hardware_video" ? "/api/real/demo_done" : "/api/demo_done", {
      method: "POST",
      body: JSON.stringify({}),
    })
  )
);

document.querySelector("#saveSummaryBtn").addEventListener("click", () =>
  handle(async () => {
    const body = await api("/api/save_summary", { method: "POST", body: JSON.stringify({}) });
    els.summaryPreview.textContent = formatSummary(body.summary);
  })
);

document.querySelector("#resetBtn").addEventListener("click", () =>
  handle(() => api("/api/reset", { method: "POST", body: JSON.stringify({}) }))
);

document.querySelector("#loadSampleBtn").addEventListener("click", () =>
  handle(() =>
    api("/api/load_replay_image", {
      method: "POST",
      body: JSON.stringify({ filename: "kitchen-counter-sample.svg" }),
    })
  )
);

document.querySelector("#uploadReplayBtn").addEventListener("click", () =>
  handle(() => {
    const file = els.imageInput.files[0];
    if (!file) {
      throw new Error("请先选择一张图片。");
    }
    const form = new FormData();
    form.append("image", file);
    return api("/api/load_replay_image", { method: "POST", body: form });
  })
);

document.querySelector("#loadVideoFileBtn").addEventListener("click", () =>
  handle(async () => {
    const file = els.videoFileInput.files[0];
    if (!file) {
      throw new Error("请先选择一个本地视频文件。");
    }
    const url = URL.createObjectURL(file);
    els.testVideo.src = url;
    els.testVideo.load();
    els.videoEmpty.style.display = "none";
    els.videoTitle.value = els.videoTitle.value || file.name;
    await api("/api/video_source", {
      method: "POST",
      body: JSON.stringify({
        kind: "local_file",
        title: els.videoTitle.value || file.name,
        url: "",
        notes: els.videoNotes.value || "本地视频文件，只在当前浏览器播放，不上传到 GitHub。",
      }),
    });
  })
);

document.querySelector("#saveVideoSourceBtn").addEventListener("click", () =>
  handle(async () => {
    const url = els.videoUrl.value.trim();
    const title = els.videoTitle.value.trim();
    const notes = els.videoNotes.value.trim();
    const isDirectVideo = /\.(mp4|webm|ogg)(\?.*)?$/i.test(url);
    if (url && isDirectVideo) {
      els.testVideo.src = url;
      els.testVideo.load();
      els.videoEmpty.style.display = "none";
    }
    await api("/api/video_source", {
      method: "POST",
      body: JSON.stringify({
        kind: url && isDirectVideo ? "url" : url ? "stock_page" : "none",
        title,
        url,
        notes,
      }),
    });
  })
);

document.querySelectorAll("[data-hardware-event]").forEach((button) => {
  button.addEventListener("click", () =>
    handle(() =>
      api("/api/hardware_event", {
        method: "POST",
        body: JSON.stringify({ event_type: button.dataset.hardwareEvent, note: els.manualNote.value }),
      })
    )
  );
});

document.querySelector("#sendStepRealBtn").addEventListener("click", () =>
  handle(() =>
    api("/api/real/send_step", {
      method: "POST",
      body: JSON.stringify({ step: currentState && currentState.current_step }),
    })
  )
);

document.querySelector("#demoDoneRealBtn").addEventListener("click", () =>
  handle(() => api("/api/real/demo_done", { method: "POST", body: JSON.stringify({}) }))
);

document.querySelector("#runsBtn").addEventListener("click", () => handle(refresh));

refresh();
