import '../app.css';
import { mount } from 'svelte';
import Nav from '../lib/islands/Nav.svelte';
import AuthForm from '../lib/islands/AuthForm.svelte';

mount(Nav, { target: document.getElementById('nav') ?? document.body });
mount(AuthForm, {
	target: document.getElementById('app') ?? document.body,
	props: { mode: 'register' }
});
