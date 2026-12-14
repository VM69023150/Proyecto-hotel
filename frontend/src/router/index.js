import {createRouter, createWebHistory} from 'vue-router'
//Layouts
import PublicLayout from '../layouts/PublicLayout.vue'
import AuthLayout from '../layouts/AuthLayout.vue';
import AdminLayout from '../layouts/AdminLayout.vue';
//Views
import HomeView from '../views/public/HomeView.vue';
import RoomsPublicView from '../views/public/RoomsPublicView.vue';
import RoomDetailView from '../views/public/RoomDetailView.vue';
import GalleryView from '../views/public/GalleryView.vue';
import LoginView from '../views/auth/LoginView.vue';





const routes = [
    //PUBLICO
    {
        path: '/',
        component: PublicLayout,
        children: [
            {path: '', name: 'home', component: HomeView},
            {path: 'gallery', name: 'homegallery', component: GalleryView},
            {path: 'rooms', name: 'rooms', component: RoomsPublicView},
            {path: 'rooms/:room_id', name: 'room-detail', component:RoomDetailView },
            {path: 'my-reservations', name: 'my-reservations', component: () => import('../views/public/MyReservationsView.vue')},
        ]
    },
    //AUTH

    {
        path: '/',
        component: AuthLayout,
        children: [
            {path: 'login', name: 'login', component: LoginView},
            {path: 'register', name: 'register', component: () => import('../views/auth/RegisterView.vue')},
            {path: 'forgot-password', name: 'forgot-password', component: () => import('../views/auth/ForgotPasswordView.vue')},
            {path: 'reset-password', name: 'reset-password', component: () => import('../views/auth/ResetPasswordView.vue')}
        ]
    },
    /*
    //USERS
    {

    },
    */
    //ADMIN
    {
        path: '/admin',
        component: AdminLayout,
        redirect: '/admin/dashboard',
        children: [
            {
                path: 'dashboard',
                name: 'admin-dashboard',
                component: () => import('../views/admin/DashboardView.vue')
            },
            {
                path: 'config',
                name: 'admin-config',
                component: () => import('../views/admin/ConfigView.vue')
            },
            {
                path: 'rooms',
                name: 'admin-rooms',
                component: () => import('../views/admin/RoomsView.vue')
            },
            {
                path: 'gallery',
                name: 'admin-gallery',
                component: () => import('../views/admin/GalleryAdminView.vue')
            },
            {
                path: 'reservations',
                name: 'admin-reservations',
                component: () => import('../views/admin/ReservationsView.vue')
            },
            {
                path: 'users',
                name: 'admin-users',
                component: () => import('../views/admin/UsersView.vue')
            },
        ]
    }
];

const router = createRouter({
    history: createWebHistory(),
    routes
});

export default router;