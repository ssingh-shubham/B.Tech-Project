// Contact page specific JavaScript

document.addEventListener("DOMContentLoaded", () => {
  const contactForm = document.getElementById("contactForm")

  if (contactForm) {
    contactForm.addEventListener("submit", (e) => {
      e.preventDefault()

      // Get form values
      const name = document.getElementById("name").value
      const email = document.getElementById("email").value
      const subject = document.getElementById("subject").value
      const message = document.getElementById("message").value

      // Basic form validation
      if (!name || !email || !subject || !message) {
        alert("Please fill in all fields")
        return
      }

      // Email validation
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      if (!emailRegex.test(email)) {
        alert("Please enter a valid email address")
        return
      }

      // Simulate form submission
      const submitBtn = contactForm.querySelector('button[type="submit"]')
      const originalText = submitBtn.textContent

      submitBtn.disabled = true
      submitBtn.textContent = "Sending..."

      // Simulate API call with timeout
      setTimeout(() => {
        // Reset form
        contactForm.reset()

        // Show success message
        alert("Thank you for your message! We will get back to you soon.")

        // Reset button
        submitBtn.disabled = false
        submitBtn.textContent = originalText
      }, 1500)
    })
  }
})
