(() => {
  "use strict";

  const root = document.documentElement;
  const THEME_KEY = "hr-site-theme";

  // 1. Theme toggle (dark default, respects saved preference)
  const applyTheme = (theme) => {
    root.setAttribute("data-theme", theme);
    const btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.setAttribute(
        "aria-label",
        theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
      );
    }
  };

  const savedTheme = localStorage.getItem(THEME_KEY);
  applyTheme(savedTheme === "light" ? "light" : "dark");

  const themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      localStorage.setItem(THEME_KEY, next);
      applyTheme(next);
    });
  }

  // 2. Mobile navigation drawer
  const menuBtn = document.getElementById("mobile-menu-btn");
  const drawer = document.getElementById("mobile-drawer");
  if (menuBtn && drawer) {
    const toggleDrawer = (open) => {
      drawer.classList.toggle("open", open);
      menuBtn.setAttribute("aria-expanded", String(open));
    };
    menuBtn.addEventListener("click", () => {
      toggleDrawer(!drawer.classList.contains("open"));
    });
    drawer.querySelectorAll("a").forEach((a) => {
      a.addEventListener("click", () => toggleDrawer(false));
    });
  }

  // 3. Scrollspy for sticky nav
  const navLinks = Array.from(document.querySelectorAll(".nav-links .nav-link"));
  const sections = navLinks
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);

  const setActiveNav = (id) => {
    navLinks.forEach((link) => {
      link.classList.toggle("active", link.getAttribute("href") === id);
    });
  };

  if (sections.length) {
    let ticking = false;
    const onScroll = () => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(() => {
        ticking = false;
        const atBottom =
          window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 24;
        if (atBottom) {
          setActiveNav(`#${sections[sections.length - 1].id}`);
          return;
        }
        const offset = 130;
        let current = sections[0];
        for (const sec of sections) {
          if (sec.getBoundingClientRect().top <= offset) {
            current = sec;
          }
        }
        setActiveNav(`#${current.id}`);
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // 4. Publications filtering & instant search
  const filterBtns = Array.from(document.querySelectorAll(".filter-btn"));
  const searchInput = document.getElementById("pub-search");
  const pubCards = Array.from(document.querySelectorAll(".pub-card"));
  const pubEmpty = document.getElementById("pub-empty");
  let activeFilter = "selected";

  const updatePublications = () => {
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    let visibleCount = 0;

    pubCards.forEach((card) => {
      const isSelected = card.dataset.selected === "true";
      const category = card.dataset.category || "";
      const haystack = card.dataset.search || "";

      const matchesFilter =
        activeFilter === "all" ||
        (activeFilter === "selected" && isSelected) ||
        category === activeFilter;

      // When actively searching while on "selected", search across all papers
      const effectiveFilterMatch = query.length > 0 && activeFilter === "selected"
        ? true
        : matchesFilter;
      const matchesQuery = query.length === 0 || haystack.includes(query);

      const show = effectiveFilterMatch && matchesQuery;
      card.classList.toggle("hidden", !show);
      if (show) visibleCount += 1;
    });

    if (pubEmpty) {
      pubEmpty.hidden = visibleCount > 0;
    }
  };

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeFilter = btn.dataset.filter || "selected";
      filterBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      updatePublications();
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", updatePublications);
  }
  updatePublications();

  // 5. BibTeX modal with copy-to-clipboard
  const bibModal = document.getElementById("bibtex-modal");
  const bibTitle = document.getElementById("bibtex-modal-title");
  const bibCode = document.getElementById("bibtex-code");
  const bibCopyBtn = document.getElementById("bibtex-copy-btn");
  const bibDownloadLink = document.getElementById("bibtex-download-link");

  const closeModal = (el) => {
    if (!el) return;
    el.classList.remove("open");
    el.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
  };

  const openBibModal = (title, bibtex, bibFile) => {
    if (!bibModal) return;
    bibTitle.textContent = title;
    bibCode.textContent = bibtex.trim();
    if (bibFile) {
      bibDownloadLink.href = bibFile;
      bibDownloadLink.hidden = false;
    } else {
      bibDownloadLink.hidden = true;
    }
    bibCopyBtn.textContent = "Copy BibTeX";
    bibModal.classList.add("open");
    bibModal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
  };

  document.querySelectorAll("[data-bibtex-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-bibtex-target");
      const scriptEl = document.getElementById(targetId);
      if (!scriptEl) return;
      openBibModal(
        btn.getAttribute("data-paper-title") || "BibTeX Citation",
        scriptEl.textContent || "",
        btn.getAttribute("data-bib-file") || ""
      );
    });
  });

  if (bibCopyBtn) {
    bibCopyBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(bibCode.textContent || "");
        bibCopyBtn.textContent = "Copied!";
        setTimeout(() => {
          bibCopyBtn.textContent = "Copy BibTeX";
        }, 1800);
      } catch {
        const range = document.createRange();
        range.selectNodeContents(bibCode);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        document.execCommand("copy");
        bibCopyBtn.textContent = "Copied!";
      }
    });
  }

  // 6. Image lightbox for project & publication figures
  const lightbox = document.getElementById("lightbox-modal");
  const lightboxImg = document.getElementById("lightbox-img");
  const lightboxCaption = document.getElementById("lightbox-caption");

  const openLightbox = (el) => {
    if (!lightbox) return;
    lightboxImg.src = el.getAttribute("data-lightbox-src") || "";
    lightboxImg.alt = el.getAttribute("data-lightbox-caption") || "";
    lightboxCaption.textContent = el.getAttribute("data-lightbox-caption") || "";
    lightbox.classList.add("open");
    lightbox.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
  };

  document.querySelectorAll("[data-lightbox-src]").forEach((el) => {
    el.addEventListener("click", () => openLightbox(el));
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openLightbox(el);
      }
    });
  });

  // Close modals on backdrop click, close buttons, or Escape
  [bibModal, lightbox].forEach((modal) => {
    if (!modal) return;
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeModal(modal);
    });
    modal.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => closeModal(modal));
    });
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeModal(bibModal);
      closeModal(lightbox);
    }
  });
})();
