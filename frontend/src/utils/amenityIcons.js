export const getAmenityIcon = (amenity = "") => {
  const text = String(amenity).toLowerCase();

  if (text.includes("wi-fi") || text.includes("wifi")) return "fa-solid fa-wifi";
  if (text.includes("aire") || text.includes("climatiz")) return "fa-solid fa-snowflake";
  if (text.includes("tv") || text.includes("televis")) return "fa-solid fa-tv";
  if (text.includes("minibar") || text.includes("bar")) return "fa-solid fa-martini-glass";
  if (text.includes("balc") || text.includes("terraza")) return "fa-solid fa-sun";
  if (text.includes("jacuzzi") || text.includes("hidromasaje") || text.includes("bañera")) return "fa-solid fa-hot-tub-person";
  if (text.includes("desayuno") || text.includes("buffet")) return "fa-solid fa-utensils";
  if (text.includes("cafet") || text.includes("café")) return "fa-solid fa-mug-saucer";
  if (text.includes("escritorio") || text.includes("trabajo") || text.includes("ejecutivo")) return "fa-solid fa-laptop";
  if (text.includes("caja fuerte") || text.includes("segur")) return "fa-solid fa-vault";
  if (text.includes("piscina")) return "fa-solid fa-person-swimming";
  if (text.includes("vista") || text.includes("panorám")) return "fa-solid fa-mountain-sun";
  if (text.includes("baño") || text.includes("ducha")) return "fa-solid fa-shower";
  if (text.includes("bata") || text.includes("secador")) return "fa-solid fa-spa";
  if (text.includes("cama") || text.includes("sofá")) return "fa-solid fa-bed";
  if (text.includes("sala") || text.includes("lounge")) return "fa-solid fa-couch";
  if (text.includes("servicio") || text.includes("24h")) return "fa-solid fa-bell-concierge";
  if (text.includes("parqueadero")) return "fa-solid fa-square-parking";
  if (text.includes("pet")) return "fa-solid fa-paw";

  return "fa-solid fa-check";
};
