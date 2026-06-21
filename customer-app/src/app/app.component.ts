import { CommonModule, NgOptimizedImage } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { environment } from '../environments/environment';

type Product = { id: number; name: string; description: string; price: string; discount_price?: string; quantity_label: string; image_url?: string; stock_quantity: number; category_id: number; };
type Category = { id: number; name: string; description: string; };

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, NgOptimizedImage],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent implements OnInit {
  private readonly customerStorageKey = 'mps_customer_profile';
  api = environment.apiBaseUrl;
  activeSection: 'shop' | 'profile' | 'cart' | 'orders' = 'shop';
  products: Product[] = [];
  categories: Category[] = [];
  cart: any = null;
  orders: any[] = [];
  selected?: Product;
  search = '';
  categoryId = '';
  customer = { id: 0, name: 'Demo Customer', email: 'demo@mps.local', phone: '9999999999', address: '42 Milk Street' };
  notice = '';
  noticeType: 'success' | 'error' = 'success';
  today = new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.restoreCustomer();
    this.loadCategories();
    this.loadProducts();
    if (this.customer.id) {
      this.loadCart();
      this.loadOrders();
    }
  }

  get sectionTitle() {
    switch (this.activeSection) {
      case 'profile':
        return 'Customer Profile';
      case 'cart':
        return 'Your Basket';
      case 'orders':
        return 'Order History';
      default:
        return 'Storefront';
    }
  }

  get cartItemCount() {
    return this.cart?.items?.reduce((sum: number, item: any) => sum + item.quantity, 0) || 0;
  }

  get cartSubtotal() {
    const total = this.cart?.items?.reduce((sum: number, item: any) => sum + Number(item.total_price), 0) || 0;
    return total.toFixed(2);
  }

  get featuredProducts() {
    return this.products.filter((product) => product.stock_quantity > 0).slice(0, 3);
  }

  get customerInitials() {
    return this.customer.name
      .split(' ')
      .filter(Boolean)
      .slice(0, 2)
      .map((part) => part[0]?.toUpperCase() || '')
      .join('') || 'MC';
  }

  setSection(section: 'shop' | 'profile' | 'cart' | 'orders') {
    this.activeSection = section;
  }

  selectCategory(categoryId: string) {
    this.categoryId = categoryId;
    this.loadProducts();
  }

  categoryValue(category: Category) {
    return String(category.id);
  }

  clearFilters() {
    this.search = '';
    this.categoryId = '';
    this.loadProducts();
  }

  asCurrency(value: string | number | undefined) {
    const amount = Number(value || 0);
    return amount.toFixed(2);
  }

  productImage(product: Product) {
    const fallbackMap: Record<string, string> = {
      'Farm Fresh Milk': 'https://images.unsplash.com/photo-1563636619-e9143da7973b',
      'Toned Milk': 'https://images.unsplash.com/photo-1559598467-f8b76c8155d0',
      'Malai Paneer': 'https://images.unsplash.com/photo-1626200419199-391ae4be7a41',
      'Cheddar Cheese Block': 'https://images.unsplash.com/photo-1452195100486-9cc805987862',
      'Homestyle Curd': 'https://images.unsplash.com/photo-1488477181946-6428a0291777',
      'Greek Yogurt': 'https://images.unsplash.com/photo-1571212515416-fca88f7f4c68',
      'A2 Cow Ghee': 'https://images.unsplash.com/photo-1621939514649-280e2ee25f60',
      'Table Butter': 'https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d',
      'Mango Lassi': 'https://images.unsplash.com/photo-1623065422902-30a2d299bbe4',
      'Masala Buttermilk': 'https://images.unsplash.com/photo-1553787499-6f913324e0ad',
      'Chocolate Milk': 'https://images.unsplash.com/photo-1519864600265-abb23847ef2c',
      'Fresh Cream': 'https://images.unsplash.com/photo-1550583724-b2692b85b150'
    };

    return this.optimizedImageUrl(product.image_url || fallbackMap[product.name] || 'https://images.unsplash.com/photo-1550583724-b2692b85b150');
  }

  optimizedImageUrl(url: string, width = 640, height = 480) {
    const separator = url.includes('?') ? '&' : '?';
    return `${url}${separator}auto=format&fit=crop&w=${width}&h=${height}&q=80`;
  }

  trackByProduct(_: number, product: Product) {
    return product.id;
  }

  trackByCategory(_: number, category: Category) {
    return category.id;
  }

  trackByCartItem(_: number, item: any) {
    return item.id;
  }

  trackByOrder(_: number, order: any) {
    return order.id ?? order.order_number;
  }

  loadProducts() {
    const params: any = { search: this.search, category_id: this.categoryId, sort: 'price_asc' };
    this.http.get<any>(`${this.api}/products`, { params }).subscribe((res) => this.products = res.data);
  }

  loadCategories() {
    this.http.get<any>(`${this.api}/categories`).subscribe((res) => this.categories = res.data);
  }

  restoreCustomer() {
    if (typeof localStorage === 'undefined') {
      return;
    }

    const stored = localStorage.getItem(this.customerStorageKey);
    if (!stored) {
      return;
    }

    try {
      const customer = JSON.parse(stored);
      if (customer?.id) {
        this.customer = customer;
      }
    } catch {
      localStorage.removeItem(this.customerStorageKey);
    }
  }

  persistCustomer() {
    if (typeof localStorage === 'undefined') {
      return;
    }
    localStorage.setItem(this.customerStorageKey, JSON.stringify(this.customer));
  }

  fetchCustomerByEmail(email: string) {
    return this.http.get<any>(`${this.api}/customers`, { params: { email } });
  }

  customerPayload() {
    return {
      name: this.customer.name,
      email: this.customer.email,
      phone: this.customer.phone,
      address: this.customer.address
    };
  }

  saveProfile() {
    const request = this.customer.id
      ? this.http.put<any>(`${this.api}/customers/${this.customer.id}`, this.customerPayload())
      : this.http.post<any>(`${this.api}/customers`, this.customerPayload());
    request.subscribe({
      next: (res) => {
        this.customer = res.data;
        this.persistCustomer();
        this.notice = 'Profile saved';
        this.noticeType = 'success';
        this.loadCart();
        this.loadOrders();
      },
      error: (err) => {
        const status = err.status;
        const message = err.error?.message || 'Could not save profile';

        // Stale localStorage ID — customer doesn't exist in this DB (e.g. after switching DBs).
        // Reset to new customer and retry as POST.
        if (status === 404 && this.customer.id) {
          this.customer = { ...this.customer, id: 0 };
          localStorage.removeItem(this.customerStorageKey);
          this.saveProfile();
          return;
        }

        // Duplicate email on POST — fetch existing record and use it.
        if (!this.customer.id && message.includes('already exists')) {
          this.fetchCustomerByEmail(this.customer.email).subscribe({
            next: (res) => {
              this.customer = res.data;
              this.persistCustomer();
              this.saveProfile();
            },
            error: () => {
              this.notice = message;
              this.noticeType = 'error';
            }
          });
          return;
        }

        this.notice = message;
        this.noticeType = 'error';
      }
    });
  }

  addToCart(product: Product) {
    if (!this.customer.id) {
      this.notice = 'Save your profile first';
      this.noticeType = 'error';
      return;
    }
    this.http.post<any>(`${this.api}/cart/items`, { customer_id: this.customer.id, product_id: product.id, quantity: 1 })
      .subscribe({
        next: () => {
          this.notice = `${product.name} added`;
          this.noticeType = 'success';
          this.loadCart();
          this.activeSection = 'cart';
        },
        error: (err) => {
          this.notice = err.error?.message;
          this.noticeType = 'error';
        }
      });
  }

  loadCart() {
    if (!this.customer.id) return;
    this.http.get<any>(`${this.api}/cart/${this.customer.id}`).subscribe((res) => this.cart = res.data);
  }

  updateQuantity(item: any, quantity: number) {
    this.http.put<any>(`${this.api}/cart/items/${item.id}`, { quantity }).subscribe(() => this.loadCart());
  }

  removeItem(item: any) {
    this.http.delete<any>(`${this.api}/cart/items/${item.id}`).subscribe(() => this.loadCart());
  }

  checkout() {
    this.http.post<any>(`${this.api}/orders`, { customer_id: this.customer.id, payment_mode: 'CASH_ON_DELIVERY' })
      .subscribe({
        next: () => {
          this.notice = 'Order confirmed';
          this.noticeType = 'success';
          this.loadCart();
          this.loadOrders();
          this.loadProducts();
          this.activeSection = 'orders';
        },
        error: (err) => {
          this.notice = err.error?.message;
          this.noticeType = 'error';
        }
      });
  }

  loadOrders() {
    if (!this.customer.id) return;
    this.http.get<any>(`${this.api}/orders/customer/${this.customer.id}`).subscribe((res) => this.orders = res.data);
  }
}
