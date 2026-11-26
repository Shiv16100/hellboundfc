// Hellbound FC – front-end interactions
(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Header: mobile nav + shadow on scroll ---------- */
  const header = $(".site-header");
  const toggle = $(".nav-toggle");
  const nav = $("#site-nav");

  toggle?.addEventListener("click", () => {
    const open = toggle.getAttribute("aria-expanded") === "true";
    toggle.setAttribute("aria-expanded", String(!open));
    nav.classList.toggle("open", !open);
  });

  const progress = $(".scroll-progress");
  const onScroll = () => {
    header?.classList.toggle("scrolled", window.scrollY > 10);
    if (progress) {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      progress.style.transform = `scaleX(${max > 0 ? window.scrollY / max : 0})`;
    }
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  onScroll();

  // Close the mobile menu after picking a link (e.g. "/#squad" on the same page).
  $$("a", nav).forEach((a) =>
    a.addEventListener("click", () => {
      toggle?.setAttribute("aria-expanded", "false");
      nav.classList.remove("open");
    })
  );

  /* ---------- Reveal-on-scroll ---------- */
  const revealEls = $$("[data-reveal]");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("visible");
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("visible"));
  }

  /* ---------- 3D tilt on cards (mouse only) ---------- */
  if (!reduceMotion && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    const MAX_TILT = 7; // degrees
    $$("[data-tilt]").forEach((card) => {
      card.addEventListener("mousemove", (e) => {
        const r = card.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        card.style.setProperty("--rx", `${(-y * MAX_TILT).toFixed(2)}deg`);
        card.style.setProperty("--ry", `${(x * MAX_TILT).toFixed(2)}deg`);
      });
      card.addEventListener("mouseleave", () => {
        card.style.removeProperty("--rx");
        card.style.removeProperty("--ry");
      });
    });
  }

  /* ---------- Animated stat counters ---------- */
  const counters = $$("[data-count]");
  const animateCount = (el) => {
    const target = Number(el.dataset.count);
    // Years read oddly when they count up from zero, so start near the target.
    const start = target > 1000 && target < 2100 ? target - 50 : 0;
    const duration = 1200;
    const t0 = performance.now();
    const step = (now) => {
      const p = Math.min((now - t0) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      const value = Math.round(start + (target - start) * eased);
      el.textContent = target >= 10000 ? value.toLocaleString("en-GB") : value;
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if ("IntersectionObserver" in window && !reduceMotion) {
    const co = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          animateCount(e.target);
          co.unobserve(e.target);
        }
      });
    }, { threshold: 0.5 });
    counters.forEach((el) => co.observe(el));
  }

  /* ---------- Filters (squad positions, gallery matches) ---------- */
  $$(".filter-bar").forEach((bar) => {
    const chips = $$(".chip[data-filter]", bar);
    const groups = $$("[data-group]", bar.closest("section"));
    chips.forEach((chip) =>
      chip.addEventListener("click", () => {
        const filter = chip.dataset.filter;
        chips.forEach((c) => c.classList.toggle("active", c === chip));
        groups.forEach((g) => {
          g.hidden = filter !== "all" && g.dataset.group !== filter;
          g.classList.remove("filter-in");
          if (!g.hidden) {
            void g.offsetWidth; // restart the animation
            g.classList.add("filter-in");
            // Anything not yet revealed inside should show straight away.
            $$("[data-reveal]", g).forEach((el) => el.classList.add("visible"));
          }
        });
      })
    );
  });

  /* ---------- Gallery lightbox ---------- */
  const lightbox = $("#lightbox");
  if (lightbox && typeof lightbox.showModal === "function") {
    const img = $("img", lightbox);
    const video = $("video", lightbox);
    const caption = $(".lb-caption", lightbox);
    const count = $(".lb-count", lightbox);
    let items = [];
    let index = 0;

    const show = (i) => {
      index = (i + items.length) % items.length;
      const item = items[index];
      const isVideo = item.classList.contains("is-video");
      const media = isVideo ? video : img;
      video.pause();
      img.hidden = isVideo;
      video.hidden = !isVideo;
      if (isVideo) {
        video.src = item.href;
        video.play().catch(() => {});
      } else {
        img.src = item.href;
        img.alt = $("img", item)?.alt ?? "";
      }
      caption.textContent = item.dataset.caption ?? "";
      count.textContent = `${index + 1} / ${items.length}`;
      media.classList.remove("zoom");
      void media.offsetWidth;
      media.classList.add("zoom");
    };

    $$("[data-lightbox]").forEach((link) =>
      link.addEventListener("click", (e) => {
        e.preventDefault();
        // Browse through the visible photos of the same match.
        items = $$(`[data-lightbox="${link.dataset.lightbox}"]`).filter((a) => a.offsetParent !== null);
        show(items.indexOf(link));
        lightbox.showModal();
        document.body.style.overflow = "hidden";
      })
    );

    $(".lb-prev", lightbox).addEventListener("click", () => show(index - 1));
    $(".lb-next", lightbox).addEventListener("click", () => show(index + 1));
    $(".lb-close", lightbox).addEventListener("click", () => lightbox.close());
    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) lightbox.close(); // click outside the photo
    });
    lightbox.addEventListener("close", () => {
      video.pause();
      document.body.style.overflow = "";
    });
    lightbox.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "ArrowRight") show(index + 1);
    });

    // Swipe left/right on touch screens.
    let touchX = null;
    lightbox.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
    lightbox.addEventListener("touchend", (e) => {
      if (touchX === null) return;
      const dx = e.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
      touchX = null;
    });
  }

  /* ---------- Contact form client-side validation ---------- */
  const form = $("#contact-form");
  if (form) {
    const rules = {
      name: (v) => (v.trim() ? "" : "Please enter your name."),
      email: (v) => (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.trim()) ? "" : "Please enter a valid email address."),
      message: (v) => (v.trim().length >= 10 ? "" : "Message should be at least 10 characters."),
    };
    const check = (input) => {
      const msg = rules[input.name]?.(input.value) ?? "";
      const field = input.closest(".field");
      field.classList.toggle("has-error", Boolean(msg));
      $(".error", field).textContent = msg;
      return !msg;
    };
    Object.keys(rules).forEach((name) => {
      const input = form.elements[name];
      input.addEventListener("blur", () => check(input));
      input.addEventListener("input", () => {
        if (input.closest(".field").classList.contains("has-error")) check(input);
      });
    });
    const sent = $("#contact-sent");
    const done = (text) => {
      $("span", sent).textContent = text;
      sent.hidden = false;
      sent.scrollIntoView({ behavior: "smooth", block: "center" });
    };
    const button = $("button[type=submit]", form);

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const results = Object.keys(rules).map((n) => check(form.elements[n]));
      if (results.includes(false)) {
        $(".has-error input, .has-error textarea", form)?.focus();
        return;
      }
      const { name, email, subject, message } = form.elements;

      if (form.dataset.mode === "email") {
        // No form service configured: open the visitor's email app instead.
        const body = `${message.value.trim()}\n\n${name.value.trim()}\n${email.value.trim()}`;
        const mailSubject = encodeURIComponent(`[${subject.value}] Website message`);
        location.href = `mailto:${form.dataset.email}?subject=${mailSubject}&body=${encodeURIComponent(body)}`;
        done("Your email app should open with the message ready. Just press send.");
        return;
      }

      button.disabled = true;
      try {
        const res = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: { Accept: "application/json" },
        });
        if (!res.ok) throw new Error(res.statusText);
        form.reset();
        done("Your message has been sent. We'll reply as soon as we can.");
      } catch {
        done(`Sorry, the message couldn't be sent. Please email us at ${form.dataset.email}.`);
      } finally {
        button.disabled = false;
      }
    });
  }
})();
