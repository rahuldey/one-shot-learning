const form = document.querySelector("form");
const controls = document.querySelector("fieldset");
const output = document.querySelector("output");
const inputs = [...document.querySelectorAll("input")];
const files = [];
const examples = [[8, 4], [8, 6], [6, 4]];
let example = 0;

function select(index, file) {
  const img = inputs[index].parentElement.querySelector("img");
  URL.revokeObjectURL(img.src);
  img.alt = file.name;
  img.hidden = false;
  img.nextElementSibling?.remove();
  img.onerror = () => {
    img.hidden = true;
    const fallback = document.createElement("span");
    fallback.textContent = file.name + " (preview unavailable)";
    img.after(fallback);
  };
  img.src = URL.createObjectURL(file);
  files[index] = file;
  output.textContent = "";
}

function replace(index, file) {
  if (!file || controls.disabled) return;
  if (!/\.(png|jpe?g|pgm)$/i.test(file.name) || file.size >= 12 * 1024 ** 2) {
    output.textContent = "Choose a JPEG, PNG or PGM under 12 MiB.";
    return;
  }
  select(index, file);
}

inputs.forEach((input, index) => {
  input.onchange = () => {
    replace(index, input.files[0]);
    input.value = "";
  };
  const card = input.parentElement;
  card.ondragover = event => {
    event.preventDefault();
    card.classList.add("drag");
  };
  card.ondragleave = () => card.classList.remove("drag");
  card.ondrop = event => {
    event.preventDefault();
    card.classList.remove("drag");
    replace(index, event.dataTransfer.files[0]);
  };
});

async function samples() {
  controls.disabled = true;
  try {
    const pair = await Promise.all(examples[example].map(async id => {
      const response = await fetch("/static/samples/" + id + ".jpg");
      if (!response.ok) throw new Error();
      return new File([await response.blob()], id + ".jpg", {type: "image/jpeg"});
    }));
    pair.forEach((file, index) => select(index, file));
    example = (example + 1) % examples.length;
  } catch {
    output.textContent = "Samples unavailable. Choose your own portraits.";
  } finally {
    controls.disabled = false;
  }
}

form.onsubmit = async event => {
  event.preventDefault();
  if (!files[0] || !files[1]) {
    output.textContent = "Select two photos first.";
    return;
  }
  controls.disabled = true;
  output.textContent = "Comparing… The first run loads the model.";
  const data = new FormData();
  data.append("firstFile", files[0]);
  data.append("secondFile", files[1]);
  try {
    const response = await fetch("/predict", {method: "POST", body: data});
    const result = await response.json();
    output.textContent = response.ok
      ? result.response + " · Distance " + result.distance.toFixed(4) + " · Match below " + result.threshold
      : result.response;
  } catch {
    output.textContent = "Comparison failed. Check that the server is running and try again.";
  } finally {
    controls.disabled = false;
  }
};

const dialog = document.querySelector("dialog");
document.querySelector("#about").onclick = () => dialog.showModal();
document.querySelector("#close").onclick = () => dialog.close();
document.querySelector("#sample").onclick = samples;
samples();
