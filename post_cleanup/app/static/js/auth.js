
console.log("[Auth] Loaded");

function togglePassword(id) {
    const inp = document.getElementById(id);
    inp.type = inp.type === "password" ? "text" : "password";
}