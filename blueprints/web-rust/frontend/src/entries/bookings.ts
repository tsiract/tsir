import '../app.css';
import { mount } from 'svelte';
import Nav from '../lib/islands/Nav.svelte';
import MyBookings from '../lib/islands/MyBookings.svelte';

mount(Nav, { target: document.getElementById('nav') ?? document.body });
mount(MyBookings, { target: document.getElementById('app') ?? document.body });
