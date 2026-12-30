import '../app.css';
import { mount } from 'svelte';
import Nav from '../lib/islands/Nav.svelte';
import BookingForm from '../lib/islands/BookingForm.svelte';

mount(Nav, { target: document.getElementById('nav') ?? document.body });
mount(BookingForm, { target: document.getElementById('app') ?? document.body });
