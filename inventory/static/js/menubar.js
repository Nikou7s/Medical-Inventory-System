/* =========================================
   1. SIDEBAR & NAVIGATION
   ========================================= */
function toggleMenu() {
    const sidebar = document.getElementById('mySidebar');
    if (sidebar) {
        sidebar.classList.toggle('active');
    }
}

// Highlight the current page link in the sidebar
document.addEventListener('DOMContentLoaded', function() {
    const currentLocation = window.location.href;
    const menuItems = document.querySelectorAll('.sidebar a');

    menuItems.forEach((item) => {
        if (item.href === currentLocation) {
            item.classList.add('active-page');
        }
    });
    
    // Also run stock check on load
    checkLowStock();
});

/* =========================================
   2. MODAL MANAGER (Handles All Popups)
   ========================================= */

// --- Functions to OPEN specific modals ---
function openModal() {
    const m = document.getElementById('addProductModal');
    if (m) m.style.display = 'flex';
}

function openSupplierModal() {
    const m = document.getElementById('addSupplierModal');
    if (m) m.style.display = 'flex';
}

function openOrderModal() {
    const m = document.getElementById('addOrderModal');
    if (m) m.style.display = 'flex';
}

// --- Functions to CLOSE specific modals ---
function closeModal() {
    const m = document.getElementById('addProductModal');
    if (m) m.style.display = 'none';
}

function closeSupplierModal() {
    const m = document.getElementById('addSupplierModal');
    if (m) m.style.display = 'none';
}

function closeOrderModal() {
    const m = document.getElementById('addOrderModal');
    if (m) m.style.display = 'none';
}

/* =========================================
   3. GLOBAL CLICK LISTENER (Close on outside click)
   ========================================= */
window.onclick = function(event) {
    const productModal = document.getElementById('addProductModal');
    const supplierModal = document.getElementById('addSupplierModal');
    const orderModal = document.getElementById('addOrderModal');
    const notificationWrapper = document.querySelector('.notification-wrapper');
    const notificationDropdown = document.getElementById('notification-dropdown');

    // Close Modals
    if (productModal && event.target == productModal) closeModal();
    if (supplierModal && event.target == supplierModal) closeSupplierModal();
    if (orderModal && event.target == orderModal) closeOrderModal();

    // Close Notification Dropdown
    if (notificationWrapper && !notificationWrapper.contains(event.target) && notificationDropdown) {
        notificationDropdown.style.display = 'none';
    }
}

/* =========================================
   4. NOTIFICATIONS (Low Stock Logic)
   ========================================= */
function toggleNotifications() {
    const dropdown = document.getElementById('notification-dropdown');
    if (dropdown) {
        dropdown.style.display = (dropdown.style.display === 'block') ? 'none' : 'block';
    }
}

async function checkLowStock() {
    try {
        const response = await fetch('/medical-inventory/api/products/');
        if (!response.ok) return;
        
        const products = await response.json();
        
        // Filter: Quantity <= Threshold
        const lowStockItems = products.filter(p => {
            const qty = parseInt(p.stock_quantity) || 0;
            const thresh = parseInt(p.threshold_value) || 10;
            return qty <= thresh;
        });
        
        const dot = document.getElementById('notification-dot');
        const list = document.getElementById('notification-list');
        
        // Update UI
        if (lowStockItems.length > 0) {
            // Show Red Dot
            if (dot) dot.style.display = 'block';
            
            // Populate Dropdown List
            if (list) {
                list.innerHTML = ''; 
                lowStockItems.forEach(p => {
                    const item = document.createElement('div');
                    item.style.padding = '12px 15px';
                    item.style.borderBottom = '1px solid #f9f9f9';
                    item.style.cursor = 'pointer';
                    item.style.transition = 'background 0.2s';
                    
                    item.innerHTML = `
                        <div style="font-size: 13px; font-weight: 600; color: #333; margin-bottom: 2px;">${p.name}</div>
                        <div style="font-size: 11px; color: #D92D20; font-weight: 600;">
                            ⚠️ Only ${p.stock_quantity} left
                        </div>
                    `;
                    
                    item.onclick = () => window.location.href = `/medical-inventory/product/${p.id}/`;
                    item.onmouseenter = () => item.style.backgroundColor = '#fef2f2';
                    item.onmouseleave = () => item.style.backgroundColor = 'white';
                    
                    list.appendChild(item);
                });
            }
        } else {
            // Hide Red Dot if healthy
            if (dot) dot.style.display = 'none';
            if (list) list.innerHTML = '<div style="padding: 20px; text-align: center; color: #888; font-size: 13px;">All stock levels are healthy ✅</div>';
        }

    } catch (error) {
        console.error("Notification check failed:", error);
    }
}