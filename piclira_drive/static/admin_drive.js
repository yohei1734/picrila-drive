(function () {
  const boot = window.__ADMIN_BOOT__ || {};
  const token = boot.token || "";
  if (!token) return;

  const state = {
    session: null,
    driveOauth: null,
  };

  const $ = (id) => document.getElementById(id);

  const els = {
    status: $("adminStatus"),
    title: $("adminAlbumTitle"),
    coverPhoto: $("adminCoverPhoto"),
    coverPicker: $("adminCoverPicker"),
    coverDesign: $("adminCoverDesign"),
    coverFocal: $("adminCoverFocal"),
    driveLayout: $("adminDriveLayout"),
    notice: $("adminNotice"),
    shareUrl: $("driveShareUrl"),
    preview: $("adminDrivePreview"),
    saveAlbumSettings: $("saveAlbumSettings"),
    saveNotice: $("saveAdminNotice"),
    syncDriveFolder: $("syncDriveFolder"),
    copyShare: $("copyDriveShareUrl"),
    copyShareHero: $("copyDriveShareUrlHero"),
    googleDriveConnectionStatus: $("googleDriveConnectionStatus"),
    googleDriveConnectLink: $("googleDriveConnectLink"),
    googleDriveDisconnectLink: $("googleDriveDisconnectLink"),
    googleDriveCallbackUrl: $("googleDriveCallbackUrl"),
  };

  function setStatus(message, kind) {
    if (!els.status) return;
    els.status.textContent = message || "";
    els.status.dataset.kind = kind || "neutral";
  }

  function api(path, options) {
    return fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    }).then(async (response) => {
      const data = await response.json().catch(() => ({}));
      if (!response.ok || data.ok === false) {
        throw new Error(data.error || "request_failed");
      }
      return data;
    });
  }

  function coverPhotoIdFromSession(session) {
    const settings = (session.metadata_json && session.metadata_json.album_settings) || {};
    return settings.cover_photo_id || (session.photos[0] && session.photos[0].id) || "";
  }

  function renderCoverOptions(session) {
    const currentId = coverPhotoIdFromSession(session);
    const options = session.photos.map((photo, index) => {
      const selected = photo.id === currentId ? " selected" : "";
      return `<option value="${photo.id}"${selected}>${String(index + 1).padStart(2, "0")} · ${photo.file_name}</option>`;
    });
    els.coverPhoto.innerHTML = options.join("");
  }

  function renderCoverPicker(session) {
    const currentId = coverPhotoIdFromSession(session);
    els.coverPicker.innerHTML = session.photos.map((photo, index) => {
      const active = photo.id === currentId ? " active" : "";
      const imageUrl = photo.drive_thumb_small_url || photo.drive_thumb_url || photo.drive_full_url || "";
      return `
        <button type="button" class="admin-cover-choice${active}" data-photo-id="${photo.id}">
          <img src="${imageUrl}" alt="${photo.file_name}" loading="lazy">
          <span>${String(index + 1).padStart(2, "0")}</span>
        </button>
      `;
    }).join("");
    els.coverPicker.querySelectorAll("[data-photo-id]").forEach((button) => {
      button.addEventListener("click", () => {
        els.coverPhoto.value = button.dataset.photoId || "";
        renderPreview(state.session);
        renderCoverPicker(state.session);
      });
    });
  }

  function renderPreview(session) {
    const settings = (session.metadata_json && session.metadata_json.album_settings) || {};
    const coverPhotoId = els.coverPhoto.value || settings.cover_photo_id || "";
    const cover = session.photos.find((photo) => photo.id === coverPhotoId) || session.photos[0];
    const notice = (session.metadata_json && session.metadata_json.admin_notice) || "";
    const layout = els.driveLayout.value || settings.drive_layout || "editorial";
    const design = els.coverDesign.value || settings.drive_cover_design || "book";
    const focal = els.coverFocal.value || settings.drive_cover_focal || "center";
    const coverUrl = cover ? (cover.drive_full_url || cover.drive_thumb_url || "") : "";
    const thumbs = session.photos.slice(0, 6).map((photo) => {
      const thumb = photo.drive_thumb_small_url || photo.drive_thumb_url || photo.drive_full_url || "";
      return `<figure><img src="${thumb}" alt="${photo.file_name}" loading="lazy"><figcaption>${photo.file_name}</figcaption></figure>`;
    }).join("");
    els.preview.innerHTML = `
      <div class="admin-preview-card drive-layout-${layout} drive-cover-${design} drive-cover-focal-${focal}">
        <div class="admin-preview-hero" style="background-image:url('${coverUrl}')">
          <div class="admin-preview-overlay"></div>
          <div class="admin-preview-copy">
            <p class="eyebrow">Public page preview</p>
            <h3>${els.title.value || session.title || "Picrila Drive"}</h3>
          </div>
        </div>
        <div class="admin-preview-body">
          ${notice ? `<p class="admin-preview-notice">${notice}</p>` : ""}
          <div class="admin-preview-grid">${thumbs}</div>
        </div>
      </div>
    `;
  }

  function bindReactivePreview() {
    [els.title, els.coverPhoto, els.coverDesign, els.coverFocal, els.driveLayout, els.notice].forEach((el) => {
      if (!el) return;
      el.addEventListener("input", () => renderPreview(state.session));
      el.addEventListener("change", () => {
        renderPreview(state.session);
        if (el === els.coverPhoto) renderCoverPicker(state.session);
      });
    });
  }

  function populate(session) {
    state.session = session;
    const settings = (session.metadata_json && session.metadata_json.album_settings) || {};
    els.title.value = session.title || "";
    els.notice.value = (session.metadata_json && session.metadata_json.admin_notice) || "";
    els.coverDesign.value = settings.drive_cover_design || "book";
    els.coverFocal.value = settings.drive_cover_focal || "center";
    els.driveLayout.value = settings.drive_layout || "editorial";
    els.shareUrl.value = new URL(session.share_url || "/", window.location.origin).toString();
    renderCoverOptions(session);
    renderCoverPicker(session);
    renderPreview(session);
  }

  function renderDriveOauth(driveOauth) {
    state.driveOauth = driveOauth || null;
    if (!driveOauth) return;
    els.googleDriveConnectionStatus.textContent = driveOauth.connected ? "Connected" : "Not connected";
    els.googleDriveConnectionStatus.dataset.connected = driveOauth.connected ? "true" : "false";
    els.googleDriveConnectLink.href = driveOauth.connect_url || "#";
    els.googleDriveDisconnectLink.href = driveOauth.disconnect_url || "#";
    els.googleDriveDisconnectLink.hidden = !driveOauth.connected;
    els.googleDriveCallbackUrl.value = driveOauth.callback_url || "";
  }

  async function loadSession() {
    setStatus("Loading session...", "neutral");
    const data = await api(`/api/admin/session/${token}`);
    populate(data.session);
    renderDriveOauth(data.drive_oauth);
    setStatus("Session loaded", "success");
  }

  async function saveNotice() {
    setStatus("Saving notice...", "neutral");
    await api(`/api/admin/session/${token}/notice`, {
      method: "POST",
      body: JSON.stringify({ notice: els.notice.value || "" }),
    });
    state.session.metadata_json = state.session.metadata_json || {};
    state.session.metadata_json.admin_notice = els.notice.value || "";
    renderPreview(state.session);
    setStatus("Notice saved", "success");
  }

  async function saveAlbumSettings() {
    setStatus("Saving album settings...", "neutral");
    const payload = {
      title: els.title.value || "",
      cover_photo_id: els.coverPhoto.value || "",
      drive_layout: els.driveLayout.value || "editorial",
      drive_cover_design: els.coverDesign.value || "book",
      drive_cover_focal: els.coverFocal.value || "center",
    };
    const data = await api(`/api/admin/session/${token}/album-settings`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    state.session.title = data.title;
    state.session.metadata_json = state.session.metadata_json || {};
    state.session.metadata_json.album_settings = data.album_settings || {};
    renderCoverPicker(state.session);
    renderPreview(state.session);
    setStatus("Album settings saved", "success");
  }

  async function syncDrive() {
    setStatus("Syncing drive folder...", "neutral");
    const data = await api(`/api/admin/session/${token}/drive-sync`, {
      method: "POST",
      body: JSON.stringify({}),
    });
    setStatus(`Drive sync complete · checked at ${data.checked_at}`, "success");
  }

  async function copyShareUrl() {
    const value = els.shareUrl.value || "";
    await navigator.clipboard.writeText(value);
    setStatus("Share URL copied", "success");
  }

  bindReactivePreview();
  els.saveNotice.addEventListener("click", () => saveNotice().catch((error) => setStatus(error.message, "error")));
  els.saveAlbumSettings.addEventListener("click", () => saveAlbumSettings().catch((error) => setStatus(error.message, "error")));
  els.syncDriveFolder.addEventListener("click", () => syncDrive().catch((error) => setStatus(error.message, "error")));
  els.copyShare.addEventListener("click", () => copyShareUrl().catch((error) => setStatus(error.message, "error")));
  els.copyShareHero.addEventListener("click", () => copyShareUrl().catch((error) => setStatus(error.message, "error")));

  loadSession().catch((error) => setStatus(error.message, "error"));
})();
