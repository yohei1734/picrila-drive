const driveBoot = window.__DRIVE_ALBUM_BOOT__ || {};
const drivePhotos = Array.isArray(driveBoot.photos) ? driveBoot.photos : [];
const driveViewer = document.getElementById("driveViewer");
const driveViewerImage = document.getElementById("driveViewerImage");
const driveViewerCaption = document.getElementById("driveViewerCaption");
const driveCloseViewer = document.getElementById("driveCloseViewer");
const drivePrev = document.getElementById("drivePrev");
const driveNext = document.getElementById("driveNext");
const driveViewerLike = document.getElementById("driveViewerLike");
const driveViewerComment = document.getElementById("driveViewerComment");
const driveStartSlideshow = document.getElementById("driveStartSlideshow");
const driveCopyShare = document.getElementById("driveCopyShare");
const driveGallery = document.getElementById("driveGallery");
let drivePhotoCards = driveGallery ? [...driveGallery.querySelectorAll(".drive-photo-card")] : [];
let driveIndex = 0;
let slideshowTimer = null;
const driveSaveTimers = new Map();
let viewerSwipe = null;

function photoUrl(photo) {
  return photo?.drive_full_url || photo?.drive_thumb_url || "";
}

function driveThumbUrl(photo) {
  return photo?.drive_thumb_small_url || photo?.drive_thumb_url || "";
}

function drivePhotoSrcset(photo) {
  const thumb = driveThumbUrl(photo);
  const full = photoUrl(photo);
  if (!thumb || !full || thumb === full) return "";
  return `${thumb} 1200w, ${full} 2400w`;
}

function refreshDriveCards() {
  drivePhotoCards = driveGallery ? [...driveGallery.querySelectorAll(".drive-photo-card")] : [];
}

function createDriveCard(photo, index) {
  const card = document.createElement("article");
  card.className = "drive-photo-card";
  card.dataset.photoIndex = String(index);
  card.style.setProperty("--photo-ratio", `${Number(photo.width || 4)} / ${Number(photo.height || 5)}`);

  const open = document.createElement("button");
  open.type = "button";
  open.className = "drive-photo-open";
  open.dataset.photoIndex = String(index);

  const image = document.createElement("img");
  image.src = driveThumbUrl(photo);
  const srcset = drivePhotoSrcset(photo);
  if (srcset) {
    image.srcset = srcset;
    image.sizes = "(max-width: 760px) calc(100vw - 36px), (max-width: 1180px) 50vw, 70vw";
  }
  image.dataset.full = photoUrl(photo);
  image.alt = photo.file_name || "";
  image.loading = "lazy";
  image.fetchPriority = "low";
  image.decoding = "async";

  const number = document.createElement("span");
  number.textContent = String(index + 1).padStart(2, "0");
  open.append(image, number);

  const like = document.createElement("button");
  like.type = "button";
  like.className = `drive-like-button${Number(photo.rating || 0) > 0 ? " active" : ""}`;
  like.dataset.photoId = photo.id;
  like.setAttribute("aria-label", "Like");
  like.setAttribute("aria-pressed", Number(photo.rating || 0) > 0 ? "true" : "false");
  const likeIcon = document.createElement("span");
  likeIcon.setAttribute("aria-hidden", "true");
  likeIcon.textContent = Number(photo.rating || 0) > 0 ? "♥" : "♡";
  const likeLabel = document.createElement("strong");
  likeLabel.textContent = Number(photo.rating || 0) > 0 ? "Liked" : "Like";
  like.append(likeIcon, likeLabel);

  card.append(open, like);
  return card;
}

function hydrateRemainingDriveCards() {
  if (!driveGallery || drivePhotos.length === 0) return;
  let nextIndex = driveGallery.querySelectorAll(".drive-photo-card").length;
  const appendChunk = () => {
    const end = Math.min(drivePhotos.length, nextIndex + 32);
    for (let index = nextIndex; index < end; index += 1) {
      driveGallery.appendChild(createDriveCard(drivePhotos[index], index));
    }
    nextIndex = end;
    refreshDriveCards();
    applyMasonryLayout(driveBoot.layout || "editorial");
    if (nextIndex < drivePhotos.length) {
      window.setTimeout(appendChunk, 32);
    }
  };
  if (nextIndex < drivePhotos.length) {
    const schedule = window.requestIdleCallback || ((callback) => window.setTimeout(callback, 80));
    schedule(appendChunk);
  }
}

function setDriveLayout(layout) {
  const value = ["editorial", "masonry", "slideshow", "grid", "magazine", "filmstrip"].includes(layout) ? layout : "editorial";
  document.body.classList.remove("drive-layout-editorial", "drive-layout-masonry", "drive-layout-slideshow", "drive-layout-grid", "drive-layout-magazine", "drive-layout-filmstrip");
  document.body.classList.add(`drive-layout-${value}`);
  document.querySelectorAll("[data-drive-layout]").forEach((button) => {
    button.classList.toggle("active", button.dataset.driveLayout === value);
  });
  applyMasonryLayout(value);
}

function photoRatioForCard(card) {
  const photo = drivePhotos[Number(card.dataset.photoIndex || 0)];
  const width = Number(photo?.width || 0);
  const height = Number(photo?.height || 0);
  if (width > 0 && height > 0) return width / height;
  return 4 / 5;
}

function masonryColumnCount() {
  const width = window.innerWidth || document.documentElement.clientWidth || 390;
  if (width < 700) return 2;
  if (width < 1120) return 3;
  return 4;
}

function restoreGalleryOrder() {
  if (!driveGallery || drivePhotoCards.length === 0) return;
  drivePhotoCards.forEach((card) => driveGallery.appendChild(card));
  driveGallery.querySelectorAll(".drive-masonry-column").forEach((column) => column.remove());
}

function applyMasonryLayout(layout = driveBoot.layout || "editorial") {
  if (!driveGallery || drivePhotoCards.length === 0) return;
  restoreGalleryOrder();
  if (layout !== "masonry") {
    driveGallery.style.removeProperty("--masonry-columns");
    return;
  }
  const count = masonryColumnCount();
  driveGallery.style.setProperty("--masonry-columns", String(count));
  const columns = Array.from({ length: count }, () => {
    const column = document.createElement("div");
    column.className = "drive-masonry-column";
    driveGallery.appendChild(column);
    return { node: column, height: 0 };
  });
  const gap = window.innerWidth < 700 ? 8 : 14;
  drivePhotoCards.forEach((card) => {
    const target = columns.reduce((shortest, column) => (column.height < shortest.height ? column : shortest), columns[0]);
    target.node.appendChild(card);
    target.height += 1 / Math.max(photoRatioForCard(card), 0.25) + gap / 200;
  });
}

function showDrivePhoto(index, autoplay = false) {
  if (!driveViewer || !driveViewerImage || drivePhotos.length === 0) return;
  driveIndex = (index + drivePhotos.length) % drivePhotos.length;
  const photo = drivePhotos[driveIndex];
  driveViewerImage.src = photoUrl(photo);
  driveViewerImage.alt = photo.file_name || "";
  if (driveViewerCaption) driveViewerCaption.textContent = `${driveIndex + 1} / ${drivePhotos.length}  ${photo.file_name || ""}`;
  syncViewerFeedback(photo);
  if (!driveViewer.open && typeof driveViewer.showModal === "function") driveViewer.showModal();
  if (autoplay) startSlideshow();
}

function stopSlideshow() {
  if (slideshowTimer) window.clearInterval(slideshowTimer);
  slideshowTimer = null;
}

function startSlideshow() {
  stopSlideshow();
  slideshowTimer = window.setInterval(() => showDrivePhoto(driveIndex + 1), 3600);
}

function changeDrivePhoto(offset) {
  stopSlideshow();
  showDrivePhoto(driveIndex + offset);
}

function closeDriveViewer() {
  stopSlideshow();
  if (!driveViewer) return;
  try {
    if (driveViewer.open && typeof driveViewer.close === "function") {
      driveViewer.close();
    }
  } catch (error) {
    // Fall back below for browsers with incomplete dialog support.
  }
  driveViewer.removeAttribute("open");
}

function interactiveViewerTarget(target) {
  return Boolean(target?.closest?.("textarea, input, button, a, label"));
}

function beginViewerSwipe(event) {
  if (!driveViewer?.open || event.pointerType === "mouse" || interactiveViewerTarget(event.target)) return;
  if (viewerSwipe) return;
  viewerSwipe = {
    pointerId: event.pointerId,
    startX: event.clientX,
    startY: event.clientY,
    lastX: event.clientX,
    lastY: event.clientY,
    swiping: false,
  };
  driveViewer.setPointerCapture?.(event.pointerId);
}

function beginViewerTouchSwipe(event) {
  if (!driveViewer?.open || viewerSwipe || interactiveViewerTarget(event.target)) return;
  const touch = event.touches?.[0];
  if (!touch) return;
  viewerSwipe = {
    pointerId: "touch",
    startX: touch.clientX,
    startY: touch.clientY,
    lastX: touch.clientX,
    lastY: touch.clientY,
    swiping: false,
  };
}

function moveViewerSwipe(event) {
  if (!viewerSwipe || event.pointerId !== viewerSwipe.pointerId) return;
  viewerSwipe.lastX = event.clientX;
  viewerSwipe.lastY = event.clientY;
  const dx = viewerSwipe.lastX - viewerSwipe.startX;
  const dy = viewerSwipe.lastY - viewerSwipe.startY;
  if (Math.abs(dx) > 18 && Math.abs(dx) > Math.abs(dy) * 1.25) {
    viewerSwipe.swiping = true;
    event.preventDefault();
  }
}

function moveViewerTouchSwipe(event) {
  if (!viewerSwipe || viewerSwipe.pointerId !== "touch") return;
  const touch = event.touches?.[0];
  if (!touch) return;
  viewerSwipe.lastX = touch.clientX;
  viewerSwipe.lastY = touch.clientY;
  const dx = viewerSwipe.lastX - viewerSwipe.startX;
  const dy = viewerSwipe.lastY - viewerSwipe.startY;
  if (Math.abs(dx) > 18 && Math.abs(dx) > Math.abs(dy) * 1.25) {
    viewerSwipe.swiping = true;
    event.preventDefault();
  }
}

function endViewerSwipe(event) {
  if (!viewerSwipe || event.pointerId !== viewerSwipe.pointerId) return;
  const { startX, startY, lastX, lastY, swiping } = viewerSwipe;
  viewerSwipe = null;
  driveViewer.releasePointerCapture?.(event.pointerId);
  finishViewerSwipe(startX, startY, lastX, lastY, swiping);
}

function endViewerTouchSwipe() {
  if (!viewerSwipe || viewerSwipe.pointerId !== "touch") return;
  const { startX, startY, lastX, lastY, swiping } = viewerSwipe;
  viewerSwipe = null;
  finishViewerSwipe(startX, startY, lastX, lastY, swiping);
}

function finishViewerSwipe(startX, startY, lastX, lastY, swiping) {
  const dx = lastX - startX;
  const dy = lastY - startY;
  if (!swiping || Math.abs(dx) < 56 || Math.abs(dx) < Math.abs(dy) * 1.35) return;
  changeDrivePhoto(dx < 0 ? 1 : -1);
}

function photoById(photoId) {
  return drivePhotos.find((photo) => String(photo.id) === String(photoId));
}

function setLikeButton(button, liked) {
  button.classList.toggle("active", liked);
  button.setAttribute("aria-pressed", liked ? "true" : "false");
  const icon = button.querySelector("span");
  if (icon) icon.textContent = liked ? "♥" : "♡";
  const label = button.querySelector("strong");
  if (label) label.textContent = liked ? "Liked" : "Like";
}

function setPhotoLike(photo, liked) {
  if (!photo) return;
  photo.rating = liked ? 1 : 0;
  document.querySelectorAll(`.drive-like-button[data-photo-id="${CSS.escape(String(photo.id))}"]`).forEach((button) => {
    setLikeButton(button, liked);
  });
  if (driveViewerLike && drivePhotos[driveIndex]?.id === photo.id) {
    driveViewerLike.classList.toggle("active", liked);
    driveViewerLike.setAttribute("aria-pressed", liked ? "true" : "false");
    const icon = driveViewerLike.querySelector("span");
    if (icon) icon.textContent = liked ? "♥" : "♡";
    const label = driveViewerLike.querySelector("strong");
    if (label) label.textContent = liked ? "Liked" : "Like";
  }
}

function syncViewerFeedback(photo) {
  const liked = Number(photo?.rating || 0) > 0;
  if (driveViewerLike) {
    driveViewerLike.classList.toggle("active", liked);
    driveViewerLike.dataset.photoId = photo?.id || "";
    driveViewerLike.setAttribute("aria-pressed", liked ? "true" : "false");
    const icon = driveViewerLike.querySelector("span");
    if (icon) icon.textContent = liked ? "♥" : "♡";
    const label = driveViewerLike.querySelector("strong");
    if (label) label.textContent = liked ? "Liked" : "Like";
  }
  if (driveViewerComment) {
    driveViewerComment.value = photo?.note || "";
    driveViewerComment.dataset.photoId = photo?.id || "";
  }
}

function markMissingImage(image) {
  const card = image.closest(".drive-photo-card");
  if (!card) {
    image.classList.add("drive-image-missing");
    image.removeAttribute("src");
    return;
  }
  if (card.classList.contains("drive-photo-missing")) return;
  card.classList.add("drive-photo-missing");
  const placeholder = document.createElement("div");
  placeholder.className = "drive-missing-placeholder";
  placeholder.innerHTML = "<strong>Photo unavailable</strong><span>Drive上の写真が見つかりません</span>";
  image.replaceWith(placeholder);
}

async function saveDriveFeedback(photoId) {
  const photo = photoById(photoId);
  if (!photo) return;
  await fetch("/api/public/rating", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      token: driveBoot.token || document.body.dataset.token || "",
      photo_id: photo.id,
      rating: Number(photo.rating || 0) > 0 ? 1 : 0,
      flag: "",
      note: photo.note || "",
    }),
  });
}

function queueDriveFeedbackSave(photoId) {
  if (driveSaveTimers.has(photoId)) {
    window.clearTimeout(driveSaveTimers.get(photoId));
  }
  driveSaveTimers.set(
    photoId,
    window.setTimeout(async () => {
      driveSaveTimers.delete(photoId);
      try {
        await saveDriveFeedback(photoId);
      } catch (error) {
        // Keep the UI optimistic; the next edit will retry.
      }
    }, 420),
  );
}

async function copyShareUrl() {
  const text = driveBoot.shareUrl || window.location.href;
  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
    } else {
      const textarea = document.createElement("textarea");
      textarea.value = text;
      textarea.setAttribute("readonly", "");
      textarea.style.position = "fixed";
      textarea.style.opacity = "0";
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand("copy");
      textarea.remove();
    }
    if (driveCopyShare) {
      driveCopyShare.textContent = "Copied";
      window.setTimeout(() => {
        driveCopyShare.textContent = "Copy link";
      }, 1400);
    }
  } catch (error) {
    if (driveCopyShare) driveCopyShare.textContent = "Copy failed";
  }
}

driveGallery?.addEventListener("click", (event) => {
  const open = event.target.closest?.(".drive-photo-open");
  if (open) {
    stopSlideshow();
    showDrivePhoto(Number(open.dataset.photoIndex || 0));
    return;
  }

  const button = event.target.closest?.(".drive-like-button");
  if (button) {
    const photo = photoById(button.dataset.photoId);
    if (!photo) return;
    const liked = Number(photo.rating || 0) <= 0;
    setPhotoLike(photo, liked);
    queueDriveFeedbackSave(photo.id);
    return;
  }
});

driveGallery?.addEventListener("error", (event) => {
  const image = event.target.closest?.(".drive-photo-open img");
  if (image) markMissingImage(image);
}, true);

document.querySelector(".drive-hero-image")?.addEventListener("error", (event) => markMissingImage(event.currentTarget), { once: true });

document.querySelectorAll("[data-drive-layout]").forEach((button) => {
  button.addEventListener("click", () => setDriveLayout(button.dataset.driveLayout));
});

let masonryResizeTimer = null;
window.addEventListener("resize", () => {
  if (!document.body.classList.contains("drive-layout-masonry")) return;
  window.clearTimeout(masonryResizeTimer);
  masonryResizeTimer = window.setTimeout(() => applyMasonryLayout("masonry"), 160);
});

driveStartSlideshow?.addEventListener("click", () => showDrivePhoto(0, true));
driveCopyShare?.addEventListener("click", copyShareUrl);
driveViewerLike?.addEventListener("click", () => {
  const photo = drivePhotos[driveIndex];
  if (!photo) return;
  const liked = Number(photo.rating || 0) <= 0;
  setPhotoLike(photo, liked);
  queueDriveFeedbackSave(photo.id);
});
driveViewerComment?.addEventListener("input", () => {
  const photo = photoById(driveViewerComment.dataset.photoId);
  if (!photo) return;
  photo.note = driveViewerComment.value;
  queueDriveFeedbackSave(photo.id);
});
driveCloseViewer?.addEventListener("click", () => {
  closeDriveViewer();
});
drivePrev?.addEventListener("click", () => {
  changeDrivePhoto(-1);
});
driveNext?.addEventListener("click", () => {
  changeDrivePhoto(1);
});
driveViewer?.addEventListener("click", (event) => {
  if (event.target === driveViewer) {
    closeDriveViewer();
  }
});
driveViewer?.addEventListener("pointerdown", beginViewerSwipe);
driveViewer?.addEventListener("pointermove", moveViewerSwipe, { passive: false });
driveViewer?.addEventListener("pointerup", endViewerSwipe);
driveViewer?.addEventListener("pointercancel", () => {
  viewerSwipe = null;
});
driveViewer?.addEventListener("touchstart", beginViewerTouchSwipe, { passive: true });
driveViewer?.addEventListener("touchmove", moveViewerTouchSwipe, { passive: false });
driveViewer?.addEventListener("touchend", endViewerTouchSwipe);
driveViewer?.addEventListener("touchcancel", () => {
  viewerSwipe = null;
});
driveViewer?.addEventListener("cancel", () => {
  stopSlideshow();
});
document.addEventListener("keydown", (event) => {
  if (!driveViewer?.open) return;
  if (event.key === "Escape") closeDriveViewer();
  if (event.key === "ArrowLeft") {
    changeDrivePhoto(-1);
  }
  if (event.key === "ArrowRight") {
    changeDrivePhoto(1);
  }
});

setDriveLayout(driveBoot.layout || "editorial");
hydrateRemainingDriveCards();
