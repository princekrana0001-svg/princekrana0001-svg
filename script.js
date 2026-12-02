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