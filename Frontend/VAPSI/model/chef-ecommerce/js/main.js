// Main JavaScript file for all pages

// Mobile Navigation Toggle
document.addEventListener("DOMContentLoaded", () => {
  const navToggle = document.querySelector(".nav-toggle")
  const navMenu = document.querySelector(".nav-menu")

  if (navToggle) {
    navToggle.addEventListener("click", () => {
      navMenu.classList.toggle("active")

      // Animate hamburger to X
      const spans = navToggle.querySelectorAll("span")
      spans.forEach((span) => span.classList.toggle("active"))
    })
  }

  // Close mobile menu when clicking outside
  document.addEventListener("click", (event) => {
    if (!event.target.closest(".nav-toggle") && !event.target.closest(".nav-menu")) {
      if (navMenu && navMenu.classList.contains("active")) {
        navMenu.classList.remove("active")

        // Reset hamburger animation
        const spans = navToggle.querySelectorAll("span")
        spans.forEach((span) => span.classList.remove("active"))
      }
    }
  })

  // Navbar background change on scroll
  const navbar = document.querySelector(".navbar")

  window.addEventListener("scroll", () => {
    if (window.scrollY > 50) {
      navbar.style.backgroundColor = "rgba(33, 33, 33, 0.95)"
      navbar.style.padding = "15px 0"
    } else {
      navbar.style.backgroundColor = "rgba(18, 18, 18, 0.9)"
      navbar.style.padding = "20px 0"
    }
  })
})

// Add active class to current page in navigation
function setActiveNavLink() {
  const currentPage = window.location.pathname.split("/").pop()
  const navLinks = document.querySelectorAll(".nav-menu a")

  navLinks.forEach((link) => {
    if (link.getAttribute("href") === currentPage) {
      link.classList.add("active")
    } else if (currentPage === "" && link.getAttribute("href") === "index.html") {
      link.classList.add("active")
    } else {
      link.classList.remove("active")
    }
  })
}

// Call the function when the DOM is loaded
document.addEventListener("DOMContentLoaded", setActiveNavLink)

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", function (e) {
    e.preventDefault()

    const targetId = this.getAttribute("href")
    if (targetId === "#") return

    const targetElement = document.querySelector(targetId)
    if (targetElement) {
      window.scrollTo({
        top: targetElement.offsetTop - 80,
        behavior: "smooth",
      })
    }
  })
})

// Add animation to elements when they come into view
function animateOnScroll() {
  const elements = document.querySelectorAll(".product-card, .feature, .section-title")

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("animate")
          observer.unobserve(entry.target)
        }
      })
    },
    {
      threshold: 0.1,
    },
  )

  elements.forEach((element) => {
    observer.observe(element)
  })
}

// Call the function when the DOM is loaded
document.addEventListener("DOMContentLoaded", animateOnScroll)
