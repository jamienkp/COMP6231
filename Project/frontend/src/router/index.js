import { createRouter, createWebHistory } from "vue-router";
import Home from "@/components/templates/Home.vue";
import Search from "@/components/templates/Search.vue";
import Library from "@/components/templates/Library.vue";
import Login from "@/components/templates/Login.vue";
import Signup from "@/components/templates/Signup.vue";
import { useAuthStore } from '@/stores/auth.js';

const requireAuth = (to, from, next) => {
  const authStore = useAuthStore()
  authStore.init()  // Ensure auth state is loaded
  
  if (!authStore.isLoggedIn) {
    next('/login')
  } else {
    next()
  }
}


const routes = [
  { path: "/", component: Home, beforeEnter: requireAuth },
  { path: "/search", component: Search, beforeEnter: requireAuth },
  { path: "/library", component: Library, beforeEnter: requireAuth },
  { path: "/collections/:genre", component: Search, beforeEnter: requireAuth },
  { path: "/login", component: Login },
  { path: "/signup", component: Signup},
  { path: "/:pathMatch(.*)*", redirect: '/' } 
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
