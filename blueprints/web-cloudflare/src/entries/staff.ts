import '../app.css';
import { mount } from 'svelte';
import Nav from '../lib/islands/Nav.svelte';
import StaffDashboard from '../lib/islands/StaffDashboard.svelte';

mount(Nav, { target: document.getElementById('nav') ?? document.body });
mount(StaffDashboard, { target: document.getElementById('app') ?? document.body });
