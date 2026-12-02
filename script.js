(() => {
  const roles = [
    "Artificial Intelligence",
    "Computer Vision",
    "Python Development",
    "Practical Problem Solving",
    "Building Useful Products"
  ];
  const focusLines = [
    "Building intelligent tools",
    "Exploring computer vision",
    "Turning ideas into apps",
    "Learning by shipping projects"
  ];
  const roleNode = document.getElementById("rotating-role");
  const focusNode = document.getElementById("console-focus");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (reduceMotion) {
    roleNode.textContent = roles[0];
    focusNode.textContent = focusLines[0];
  } else {
    let roleIndex = 0;
    let focusIndex = 0;
    let charIndex = roles[0].length;
    let deleting = false;
    function typeRole() {
      const current = roles[roleIndex];
      roleNode.textContent = current.slice(0, charIndex);
      if (!deleting && charIndex < current.length) {
        charIndex++;
        window.setTimeout(typeRole, 62);
      } else if (!deleting) {
        deleting = true;
        window.setTimeout(typeRole, 1450);
      } else if (charIndex > 0) {
        charIndex--;
        window.setTimeout(typeRole, 28);
      } else {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        window.setTimeout(typeRole, 260);
      }
    }
    window.setTimeout(typeRole, 900);
    window.setInterval(() => {
      focusIndex = (focusIndex + 1) % focusLines.length;
      focusNode.textContent = focusLines[focusIndex];
    }, 3200);
  }

  const progressBar = document.getElementById("scroll-progress-bar");
  const navLinks = Array.from(document.querySelectorAll("nav a"));
  const sections = navLinks.map((link) => document.querySelector(link.getAttribute("href"))).filter(Boolean);

  function updateScrollUI() {
    const scrollable = document.documentElement.scrollHeight - window.innerHeight;
    const progress = scrollable > 0 ? (window.scrollY / scrollable) * 100 : 0;
    if (progressBar) progressBar.style.width = progress + "%";
  }
  window.addEventListener("scroll", updateScrollUI, { passive: true });
  updateScrollUI();

  if ("IntersectionObserver" in window && sections.length) {
    const sectionObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          navLinks.forEach((link) => {
            const active = link.getAttribute("href") === "#" + entry.target.id;
            link.classList.toggle("active", active);
            if (active) link.setAttribute("aria-current", "location");
            else link.removeAttribute("aria-current");
          });
        }
      });
    }, { rootMargin: "-25% 0px -60% 0px" });
    sections.forEach((section) => sectionObserver.observe(section));
  }

  document.querySelectorAll(".project-card").forEach((card) => {
    card.addEventListener("pointermove", (event) => {
      const bounds = card.getBoundingClientRect();
      card.style.setProperty("--mx", (event.clientX - bounds.left) + "px");
      card.style.setProperty("--my", (event.clientY - bounds.top) + "px");
    });
  });

  const year = document.getElementById("year");
  year.textContent = new Date().getFullYear();

  const revealItems = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealItems.forEach((item) => observer.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("visible"));
  }
})();