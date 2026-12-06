
/* =========================================================
   NOIR — INTERACTIVE FRONTEND

   Features:
   1. Mobile navigation
   2. Django shopping cart integration
   3. Wishlist with Local Storage
   4. Product search
   5. Newsletter feedback
   6. Notification system

   IMPORTANT:
   Shopping cart is managed by Django Sessions.
   Wishlist is managed by Local Storage.
========================================================= */


/* =========================================================
   01. LOCAL STORAGE HELPERS
========================================================= */

const STORAGE_KEYS = {
    wishlist: "noir_wishlist"
};

function readStorage(key, fallback = []) {
    try {
        const data = localStorage.getItem(key);
        return data ? JSON.parse(data) : fallback;
    } catch (error) {
        console.error("Storage read error:", error);
        return fallback;
    }
}

function writeStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
        console.error("Storage write error:", error);
    }
}


/* =========================================================
   02. MOBILE NAVIGATION
========================================================= */

const mobileMenuButton = document.querySelector(".mobile-menu-btn");
const navigation = document.querySelector(".navigation");

if (mobileMenuButton && navigation) {

    mobileMenuButton.setAttribute("aria-expanded", "false");

    function closeMobileMenu() {

        navigation.classList.remove("active");

        mobileMenuButton.setAttribute("aria-expanded", "false");
        mobileMenuButton.setAttribute("aria-label", "Open menu");

        mobileMenuButton.innerHTML =
            '<i class="fa-solid fa-bars"></i>';
    }

    mobileMenuButton.addEventListener("click", () => {

        const isOpen = navigation.classList.toggle("active");

        mobileMenuButton.setAttribute("aria-expanded", String(isOpen));

        mobileMenuButton.setAttribute(
            "aria-label",
            isOpen ? "Close menu" : "Open menu"
        );

        mobileMenuButton.innerHTML = isOpen
            ? '<i class="fa-solid fa-xmark"></i>'
            : '<i class="fa-solid fa-bars"></i>';

    });


    // Close menu after clicking a navigation link.

    navigation.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", closeMobileMenu);

    });


    // Close menu when clicking outside.

    document.addEventListener("click", event => {

        const clickedInsideMenu = navigation.contains(event.target);
        const clickedMenuButton = mobileMenuButton.contains(event.target);

        if (!clickedInsideMenu && !clickedMenuButton) {
            closeMobileMenu();
        }

    });

}


/* =========================================================
   03. DJANGO SHOPPING CART
========================================================= */

/*
   The shopping cart is now managed by Django Sessions.

   We no longer use Local Storage for cart products.

   Product additions, quantity updates and removals
   are handled through Django POST requests.

   The cart counter is rendered by Django templates.
*/


/* =========================================================
   04. QUICK ADD FORMS
========================================================= */

/*
   Quick Add buttons must be inside forms with:

   class="quick-add-form"
   method="POST"
   action="{% url 'add_to_cart' product.id %}"

   Django handles the actual cart operation.
*/

const quickAddForms = document.querySelectorAll(".quick-add-form");

quickAddForms.forEach(form => {

    form.addEventListener("submit", () => {

        const button = form.querySelector(".quick-add-btn");

        if (!button) return;

        button.disabled = true;
        button.textContent = "ADDING...";

    });

});


/* =========================================================
   05. WISHLIST
========================================================= */

let wishlist = readStorage(STORAGE_KEYS.wishlist);


function updateWishlistButtons() {

    const wishlistButtons = document.querySelectorAll(".wishlist-btn");

    wishlistButtons.forEach(button => {

        const productCard = button.closest(".product-card");

        if (!productCard) return;

        const productName =
            productCard.querySelector(".product-info h3")
                ?.textContent.trim();

        if (!productName) return;

        const isFavorite = wishlist.some(item => {
            return item.name === productName;
        });

        const icon = button.querySelector("i");

        if (!icon) return;

        icon.classList.toggle("fa-solid", isFavorite);
        icon.classList.toggle("fa-regular", !isFavorite);

        button.classList.toggle("is-favorite", isFavorite);

        button.setAttribute(
            "aria-pressed",
            String(isFavorite)
        );

    });

}


document.querySelectorAll(".wishlist-btn").forEach(button => {

    button.addEventListener("click", event => {

        event.preventDefault();
        event.stopPropagation();

        const productCard = button.closest(".product-card");

        if (!productCard) return;

        const productName =
            productCard.querySelector(".product-info h3")
                ?.textContent.trim();

        const productPrice =
            productCard.querySelector(".product-price")
                ?.textContent.trim();

        const productImage =
            productCard.querySelector(".product-image img")
                ?.getAttribute("src");

        if (!productName) return;

        const existingIndex = wishlist.findIndex(item => {
            return item.name === productName;
        });

        if (existingIndex !== -1) {

            wishlist.splice(existingIndex, 1);

            showNotification(
                `${productName} removed from wishlist`
            );

        } else {

            wishlist.push({
                name: productName,
                price: productPrice || "",
                image: productImage || ""
            });

            showNotification(
                `${productName} added to wishlist`
            );

        }

        writeStorage(STORAGE_KEYS.wishlist, wishlist);

        updateWishlistButtons();

    });

});


/* =========================================================
   06. SEARCH
========================================================= */

const searchButton = document.querySelector(".search-toggle");
const header = document.querySelector(".header");

let searchPanel = null;


function createSearchPanel() {

    if (searchPanel || !header) return;

    searchPanel = document.createElement("div");

    searchPanel.className = "search-panel";

    searchPanel.innerHTML = `
        <div class="search-panel-inner">

            <i class="fa-solid fa-magnifying-glass"></i>

            <input
                type="search"
                class="search-input"
                placeholder="Search products..."
                aria-label="Search products"
            >

            <button
                class="search-close"
                aria-label="Close search"
            >
                <i class="fa-solid fa-xmark"></i>
            </button>

        </div>
    `;

    header.appendChild(searchPanel);

    const input = searchPanel.querySelector(".search-input");

    const closeButton =
        searchPanel.querySelector(".search-close");

    input.addEventListener("input", () => {

        filterProducts(input.value);

    });

    closeButton.addEventListener("click", closeSearch);

    input.focus();

}


function filterProducts(searchTerm) {

    const cards = document.querySelectorAll(".product-card");

    const normalizedSearch =
        searchTerm.toLowerCase().trim();

    cards.forEach(card => {

        const name =
            card.querySelector(".product-info h3")
                ?.textContent.toLowerCase() || "";

        const category =
            card.querySelector(".product-category")
                ?.textContent.toLowerCase() || "";

        const matches =
            name.includes(normalizedSearch) ||
            category.includes(normalizedSearch);

        card.style.display = matches ? "" : "none";

    });

}


function closeSearch() {

    if (searchPanel) {

        searchPanel.remove();
        searchPanel = null;

    }

    // Restore all product cards.

    document.querySelectorAll(".product-card").forEach(card => {

        card.style.display = "";

    });

}


if (searchButton && header) {

    searchButton.addEventListener("click", () => {

        if (searchPanel) {
            closeSearch();
        } else {
            createSearchPanel();
        }

    });

}


/* =========================================================
   07. NEWSLETTER FEEDBACK
========================================================= */

const newsletterForm =
    document.querySelector(".newsletter-form");


if (newsletterForm) {

    newsletterForm.addEventListener("submit", event => {

        event.preventDefault();

        const emailInput =
            newsletterForm.querySelector("input");

        const email = emailInput.value.trim();

        if (!email) return;

        showNotification(
            "Thank you for your interest in NOIR!"
        );

        newsletterForm.reset();

    });

}


/* =========================================================
   08. NOTIFICATION SYSTEM
========================================================= */

function showNotification(message) {

    let notification =
        document.querySelector(".noir-notification");

    if (!notification) {

        notification = document.createElement("div");

        notification.className = "noir-notification";

        document.body.appendChild(notification);

    }

    notification.textContent = message;

    notification.classList.add("show");

    clearTimeout(notification.hideTimer);

    notification.hideTimer = setTimeout(() => {

        notification.classList.remove("show");

    }, 2500);

}


/* =========================================================
   09. INITIALIZATION
========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    updateWishlistButtons();

    console.log(
        "NOIR frontend initialized successfully."
    );

});
