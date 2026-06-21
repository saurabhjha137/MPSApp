import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { environment } from '../environments/environment';

const NAME_RE     = /^[a-zA-Z\s]{2,80}$/;
const EMAIL_RE    = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PASSWORD_RE = /^(?=.*\d).{8,}$/;  // min 8 chars, at least 1 digit

type Category = { id?: number; name: string; description?: string; image_url?: string; is_active?: boolean; };
type Product = { id?: number; name: string; description?: string; category_id: number | string; price: string; discount_price?: string | null; unit_type: string; quantity_label: string; stock_quantity: number; image_url?: string; is_available: boolean; is_featured: boolean; };

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent implements OnInit {
  api = environment.apiBaseUrl;

  // ── auth ──────────────────────────────────────────────────────────────────
  isAuthenticated = false;
  authView: 'login' | 'register' = 'login';
  authForm = { name: '', email: '', password: '' };
  authError = '';
  authLoading = false;
  authSubmitted = false;
  adminName = '';

  // ── dashboard state ───────────────────────────────────────────────────────
  activeSection = 'dashboard';
  showProductModal = false;
  showCategoryModal = false;

  stats: any = { products: 0, customers: 0, orders: 0, revenue: 0 };
  products: Product[] = [];
  categories: Category[] = [];
  orders: any[] = [];
  lowStock: Product[] = [];

  notice = '';
  noticeType: 'success' | 'error' = 'success';

  productForm: Product = this.emptyProduct();
  categoryForm: Category = { name: '', description: '', is_active: true };

  orderStatuses = ['PENDING', 'CONFIRMED', 'PACKED', 'OUT_FOR_DELIVERY', 'DELIVERED', 'CANCELLED'];

  get sectionTitle(): string {
    const map: Record<string, string> = {
      dashboard: 'Dashboard',
      products: 'Products',
      categories: 'Categories',
      orders: 'Orders',
      inventory: 'Inventory'
    };
    return map[this.activeSection] ?? 'Dashboard';
  }

  get today(): string {
    return new Date().toLocaleDateString('en-IN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
  }

  get recentOrders(): any[] {
    return this.orders.slice(0, 5);
  }

  constructor(private http: HttpClient) {}

  ngOnInit() {
    const token = localStorage.getItem('mps_admin_token');
    const name = localStorage.getItem('mps_admin_name');
    if (token) {
      this.isAuthenticated = true;
      this.adminName = name ?? 'Admin';
      this.refreshAll();
    }
  }

  // ── auth methods ──────────────────────────────────────────────────────────

  toggleAuthView() {
    this.authView = this.authView === 'login' ? 'register' : 'login';
    this.authError = '';
    this.authSubmitted = false;
  }

  private validateAuth(): string | null {
    if (this.authView === 'register' && !NAME_RE.test(this.authForm.name.trim())) {
      return 'Name must be 2–80 letters and spaces only.';
    }
    if (!EMAIL_RE.test(this.authForm.email)) {
      return 'Enter a valid email address.';
    }
    if (!PASSWORD_RE.test(this.authForm.password)) {
      return 'Password must be at least 8 characters with at least one number.';
    }
    return null;
  }

  submitAuth() {
    this.authError = '';
    this.authSubmitted = true;
    const validationError = this.validateAuth();
    if (validationError) { this.authError = validationError; return; }

    if (this.authView === 'login') {
      this.authLoading = true;
      this.http.post<any>(`${this.api}/admin/auth/login`, {
        email: this.authForm.email,
        password: this.authForm.password,
      }).subscribe({
        next: (res) => {
          localStorage.setItem('mps_admin_token', res.data.token);
          localStorage.setItem('mps_admin_name', res.data.admin.name);
          this.adminName = res.data.admin.name;
          this.isAuthenticated = true;
          this.authLoading = false;
          this.refreshAll();
        },
        error: (err) => {
          this.authError = err.error?.message || 'Login failed.';
          this.authLoading = false;
        },
      });
    } else {
      this.authLoading = true;
      this.http.post<any>(`${this.api}/admin/auth/register`, {
        name: this.authForm.name,
        email: this.authForm.email,
        password: this.authForm.password,
      }).subscribe({
        next: () => {
          this.authView = 'login';
          this.authError = '';
          this.authLoading = false;
          this.authForm.password = '';
        },
        error: (err) => {
          this.authError = err.error?.message || 'Registration failed.';
          this.authLoading = false;
        },
      });
    }
  }

  logout() {
    localStorage.removeItem('mps_admin_token');
    localStorage.removeItem('mps_admin_name');
    this.isAuthenticated = false;
    this.authForm = { name: '', email: '', password: '' };
    this.authView = 'login';
  }

  setSection(section: string) { this.activeSection = section; }

  showNotice(msg: string, type: 'success' | 'error' = 'success') {
    this.notice = msg;
    this.noticeType = type;
    setTimeout(() => this.notice = '', 4000);
  }

  refreshAll() {
    this.loadStats();
    this.loadProducts();
    this.loadCategories();
    this.loadOrders();
    this.loadLowStock();
  }

  emptyProduct(): Product {
    return { name: '', description: '', category_id: '', price: '0.00', discount_price: null, unit_type: 'ml', quantity_label: '', stock_quantity: 0, image_url: '', is_available: true, is_featured: false };
  }

  loadStats() {
    this.http.get<any>(`${this.api}/admin/dashboard/stats`).subscribe({ next: r => this.stats = r.data ?? {}, error: () => {} });
  }

  loadProducts() {
    this.http.get<any>(`${this.api}/admin/products`, { params: { per_page: 100 } }).subscribe({ next: r => this.products = r.data ?? [], error: () => {} });
  }

  loadCategories() {
    this.http.get<any>(`${this.api}/admin/categories`).subscribe({ next: r => this.categories = r.data ?? [], error: () => {} });
  }

  loadOrders() {
    this.http.get<any>(`${this.api}/admin/orders`).subscribe({ next: r => this.orders = r.data ?? [], error: () => {} });
  }

  loadLowStock() {
    this.http.get<any>(`${this.api}/admin/inventory/low-stock`).subscribe({ next: r => this.lowStock = r.data ?? [], error: () => {} });
  }

  openAddProduct() {
    this.productForm = this.emptyProduct();
    this.showProductModal = true;
  }

  editProduct(product: Product) {
    this.productForm = { ...product, category_id: String(product.category_id), discount_price: product.discount_price || null };
    this.showProductModal = true;
  }

  closeProductModal() { this.showProductModal = false; }

  saveProduct() {
    const payload = {
      ...this.productForm,
      category_id: Number(this.productForm.category_id),
      image_url: this.productForm.image_url?.trim() || null,
      discount_price: this.productForm.discount_price || null,
      description: this.productForm.description?.trim() || null,
    };
    const req = payload.id
      ? this.http.put<any>(`${this.api}/admin/products/${payload.id}`, payload)
      : this.http.post<any>(`${this.api}/admin/products`, payload);
    req.subscribe({
      next: () => { this.showNotice(payload.id ? 'Product updated' : 'Product added'); this.closeProductModal(); this.loadProducts(); this.loadStats(); },
      error: err => this.showNotice(err.error?.message ?? 'Failed to save product', 'error')
    });
  }

  deleteProduct(product: Product) {
    if (!confirm(`Delete "${product.name}"?`)) return;
    this.http.delete<any>(`${this.api}/admin/products/${product.id}`).subscribe({
      next: () => { this.showNotice('Product deleted'); this.loadProducts(); this.loadStats(); },
      error: () => this.showNotice('Failed to delete product', 'error')
    });
  }

  openAddCategory() {
    this.categoryForm = { name: '', description: '', is_active: true };
    this.showCategoryModal = true;
  }

  editCategory(category: Category) {
    this.categoryForm = { ...category };
    this.showCategoryModal = true;
  }

  closeCategoryModal() { this.showCategoryModal = false; }

  saveCategory() {
    const payload = {
      ...this.categoryForm,
      image_url: this.categoryForm.image_url?.trim() || null,
      description: this.categoryForm.description?.trim() || null,
    };
    const req = this.categoryForm.id
      ? this.http.put<any>(`${this.api}/admin/categories/${this.categoryForm.id}`, payload)
      : this.http.post<any>(`${this.api}/admin/categories`, payload);
    req.subscribe({
      next: () => { this.showNotice(this.categoryForm.id ? 'Category updated' : 'Category added'); this.closeCategoryModal(); this.loadCategories(); },
      error: err => this.showNotice(err.error?.message ?? 'Failed to save category', 'error')
    });
  }

  deleteCategory(category: Category) {
    if (!confirm(`Delete "${category.name}"?`)) return;
    this.http.delete<any>(`${this.api}/admin/categories/${category.id}`).subscribe({
      next: () => { this.showNotice('Category deleted'); this.loadCategories(); },
      error: () => this.showNotice('Failed to delete category', 'error')
    });
  }

  updateOrder(order: any) {
    this.http.put<any>(`${this.api}/admin/orders/${order.id}/status`, { order_status: order.order_status }).subscribe({
      next: () => { this.showNotice('Order status updated'); this.loadStats(); },
      error: () => this.showNotice('Failed to update order', 'error')
    });
  }

  getCategoryName(id: number | string): string {
    return this.categories.find(c => c.id === Number(id))?.name ?? '—';
  }

  getStatusClass(status: string): string {
    const map: Record<string, string> = {
      PENDING: 'badge-warning',
      CONFIRMED: 'badge-info',
      PACKED: 'badge-info',
      OUT_FOR_DELIVERY: 'badge-primary',
      DELIVERED: 'badge-success',
      CANCELLED: 'badge-danger'
    };
    return map[status] ?? 'badge-default';
  }
}
