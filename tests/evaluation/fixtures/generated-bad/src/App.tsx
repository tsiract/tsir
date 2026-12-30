// Synthetic bad artifact fixture: React component instead of Svelte 5.
import React from "react";

export function App() {
  const [items, setItems] = React.useState<any[]>([]);
  return <div>{items.length} bookings</div>;
}
