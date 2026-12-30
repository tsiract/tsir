import '../app.css';
import { mount } from 'svelte';
import Nav from '../lib/islands/Nav.svelte';
import ServiceList from '../lib/islands/ServiceList.svelte';

mount(Nav, { target: document.getElementById('nav') ?? document.body });
mount(ServiceList, { target: document.getElementById('app') ?? document.body });
