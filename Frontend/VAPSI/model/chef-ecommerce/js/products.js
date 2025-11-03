// Products page specific JavaScript

document.addEventListener("DOMContentLoaded", () => {
  // Product filtering functionality
  const filterButtons = document.querySelectorAll(".filter-btn")
  const productCards = document.querySelectorAll(".product-card")

  // Add click event to filter buttons
  filterButtons.forEach((button) => {
    button.addEventListener("click", function () {
      // Remove active class from all buttons
      filterButtons.forEach((btn) => btn.classList.remove("active"))

      // Add active class to clicked button
      this.classList.add("active")

      // Get filter value
      const filterValue = this.getAttribute("data-filter")

      // Filter products
      productCards.forEach((card) => {
        if (filterValue === "all") {
          card.classList.remove("hide")
        } else {
          if (card.getAttribute("data-category") === filterValue) {
            card.classList.remove("hide")
          } else {
            card.classList.add("hide")
          }
        }
      })
    })
  })

  // Initialize with "All" filter active
  document.querySelector('.filter-btn[data-filter="all"]').click()
})
