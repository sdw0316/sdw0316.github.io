// Easter egg: ↑ ↑ ↓ ↓ ← → ← →, then one more input to fire it:
// any other key or a click on a computer; on a phone, swipe the arrows and tap once.
// It switches the whole site into "stage mode": the guitarist side of Dowon Song.
// The same code (or the "Back to research" button) switches back.
(function () {
  var root = document.documentElement;
  var SEQ = ["arrowup", "arrowup", "arrowdown", "arrowdown", "arrowleft", "arrowright", "arrowleft", "arrowright"];
  var progress = 0;
  var player = document.querySelector(".stage-video");
  var covers = document.querySelector(".covers");
  var mobileVideos = window.matchMedia("(max-width: 640px)");

  function showVideo(container, id, title, autoplay) {
    var frame = container.querySelector("iframe") || document.createElement("iframe");
    frame.title = title || "Featured video";
    frame.loading = autoplay ? "eager" : "lazy";
    frame.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture";
    frame.allowFullscreen = true;
    frame.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id)
      + "?playsinline=1" + (autoplay ? "&autoplay=1" : "");
    if (!frame.parentNode) container.appendChild(frame);
    return frame;
  }

  function loadMedia() {
    document.querySelectorAll(".stage-only img[data-src], img.stage-only[data-src]").forEach(function (img) {
      if (!img.getAttribute("src")) img.src = img.dataset.src;
    });
    if (player && !mobileVideos.matches && !player.querySelector("iframe")) {
      showVideo(player, player.dataset.video, player.dataset.title, false);
    }
  }

  function videoCard(video) {
    var li = document.createElement("li");
    var link = document.createElement("a");
    var id = encodeURIComponent(video.id);
    link.href = "https://www.youtube.com/watch?v=" + id;
    link.target = "_blank";
    link.rel = "noopener";
    var image = document.createElement("img");
    image.dataset.src = "https://i.ytimg.com/vi/" + id + "/hqdefault.jpg";
    image.alt = "";
    var title = document.createElement("span");
    title.lang = "ko";
    title.textContent = video.title;
    link.append(image, title);
    li.appendChild(link);
    return li;
  }

  // The video list is refreshed daily by scripts/update_videos.py (GitHub Actions).
  // If it cannot be loaded, the cards already in index.html stay as they are.
  var videosLoaded = false;
  function loadVideos() {
    if (videosLoaded) return Promise.resolve();
    return fetch("assets/data/videos.json", { cache: "no-cache" })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) {
        if (!data || !data.featured || !data.covers || !data.covers.length) return;
        // Keep an inline video playing if the visitor chose a fallback card before the feed loaded.
        if (covers.querySelector(".is-playing")) return;
        videosLoaded = true;
        player.dataset.video = data.featured.id;
        player.dataset.title = data.featured.title;
        var featuredCard = videoCard(data.featured);
        featuredCard.className = "mobile-featured";
        covers.replaceChildren(featuredCard, ...data.covers.map(videoCard));
      })
      .catch(function () {});
  }

  if (player && covers) {
    covers.addEventListener("click", function (event) {
      var link = event.target.closest("a");
      if (!link || event.defaultPrevented || event.button !== 0
          || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      var id = new URL(link.href).searchParams.get("v");
      if (!id || !/^[\w-]{11}$/.test(id)) return;

      event.preventDefault();
      var container = player;
      if (mobileVideos.matches) {
        var card = link.closest("li");
        if (card.classList.contains("is-playing")) return;
        unloadVideo();
        card.classList.add("is-playing");
        container = document.createElement("div");
        container.className = "stage-video";
        card.insertBefore(container, link);
      } else {
        player.scrollIntoView();
      }
      var frame = showVideo(container, id, link.textContent.trim(), true);
      if (event.detail === 0) frame.focus({ preventScroll: true });
    });

    mobileVideos.addEventListener("change", function () {
      if (!root.classList.contains("stage-mode")) return;
      unloadVideo();
      loadMedia();
    });
  }

  function unloadVideo() {
    var currentCard = covers && covers.querySelector(".is-playing");
    if (currentCard) {
      currentCard.querySelector(".stage-video").remove();
      currentCard.classList.remove("is-playing");
    }
    var frame = player && player.querySelector("iframe");
    if (frame) frame.remove();
  }

  function setStage(on) {
    if (on === root.classList.contains("stage-mode")) return;
    if (on) {
      loadVideos().then(function () {
        if (root.classList.contains("stage-mode")) loadMedia();
      });
    } else {
      unloadVideo();
    }
    root.classList.toggle("stage-mode", on);
    window.scrollTo(0, 0);
  }

  // The blog's shortcut opens the stage on the homepage.
  var script = document.currentScript;
  var siteRoot = script ? new URL("../../", script.src).href : "/";
  var hasStage = !!document.getElementById("stage");

  function toggle() {
    if (!hasStage) {
      location.href = siteRoot + "index.html#side-b";
      return;
    }
    setStage(!root.classList.contains("stage-mode"));
  }

  var lastInput = 0;

  // One arrow of the code; a pause of over 5 seconds starts it over.
  function feedArrow(key) {
    var now = Date.now();
    if (now - lastInput > 5000) progress = 0;
    lastInput = now;
    progress = key === SEQ[progress] ? progress + 1 : key === SEQ[0] ? 1 : 0;
  }

  // The finishing input (any key, click or tap) fires only after all eight arrows.
  function finish() {
    var ready = progress === SEQ.length && Date.now() - lastInput <= 5000;
    progress = 0;
    if (ready) toggle();
  }

  document.addEventListener("keydown", function (event) {
    var key = (event.key || "").toLowerCase();
    if (key.indexOf("arrow") === 0) {
      feedArrow(key);
    } else if (!/^(shift|control|alt|meta|capslock|fn)$/.test(key)) {
      finish();
    }
  });

  document.addEventListener("click", function (event) {
    if (progress !== SEQ.length) return;
    if (event.target.closest("a, button, iframe, input")) return;
    finish();
  });

  // Touch: a swipe is an arrow, in the direction the finger moves.
  // The finishing tap arrives as an ordinary click.
  // Once a vertical swipe starts scrolling the page, the browser may stop
  // reporting the finger (touchcancel, or no final position), so the distance
  // the page scrolled stands in for the finger's movement.
  var touch = null;
  document.addEventListener("touchstart", function (event) {
    if (event.touches.length !== 1) { touch = null; return; }
    var t = event.touches[0];
    touch = { x: t.clientX, y: t.clientY, lastX: t.clientX, lastY: t.clientY, sx: window.scrollX, sy: window.scrollY };
  }, { passive: true });

  document.addEventListener("touchmove", function (event) {
    if (!touch || !event.touches.length) return;
    touch.lastX = event.touches[0].clientX;
    touch.lastY = event.touches[0].clientY;
  }, { passive: true });

  function endTouch(event) {
    if (!touch) return;
    var start = touch;
    touch = null;
    var t = event.changedTouches && event.changedTouches[0];
    var x = t ? t.clientX : start.lastX;
    var y = t ? t.clientY : start.lastY;
    var dx = x - start.x;
    var dy = y - start.y;
    var scrolledX = start.sx - window.scrollX;
    var scrolledY = start.sy - window.scrollY;
    if (Math.abs(scrolledX) > Math.abs(dx)) dx = scrolledX;
    if (Math.abs(scrolledY) > Math.abs(dy)) dy = scrolledY;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 30) return;
    feedArrow(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "arrowright" : "arrowleft") : (dy > 0 ? "arrowdown" : "arrowup"));
  }

  document.addEventListener("touchend", endTouch, { passive: true });
  document.addEventListener("touchcancel", endTouch, { passive: true });

  var stagePhoto = document.querySelector("img.portrait.stage-only");
  if (stagePhoto) {
    stagePhoto.addEventListener("error", function () {
      stagePhoto.src = "assets/profile.jpg";
    });
  }

  var back = document.querySelector(".back-to-lab");
  if (back) back.addEventListener("click", function () { setStage(false); });

  // Arriving from another page with the code already entered.
  if (hasStage && location.hash === "#side-b") {
    history.replaceState(null, "", location.pathname + location.search);
    setStage(true);
  }
})();
