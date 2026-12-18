// Shows a loading screen while the AI analyses photos, and previews chosen files.
document.addEventListener("DOMContentLoaded", () => {
  const f = document.getElementById("analyzeform");
  if (f) f.addEventListener("submit", () => { document.getElementById("loading").style.display = "flex"; });
  const geo = document.getElementById("geo");
  if (geo) geo.addEventListener("click", () => {
    if (!navigator.geolocation) return alert("Location is not supported on this device. Type your place instead.");
    navigator.geolocation.getCurrentPosition(
      p => { location.href = "?lat=" + p.coords.latitude.toFixed(3) + "&lon=" + p.coords.longitude.toFixed(3); },
      () => alert("Location permission was not given. Type your place instead."));
  });
});
