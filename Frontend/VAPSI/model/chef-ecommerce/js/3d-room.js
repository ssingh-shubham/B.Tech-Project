// 3D Room page with Three.js

// Import Three.js (already included in HTML)
const THREE = window.THREE

// Global variables
let scene, camera, renderer, controls
let raycaster, mouse
let kitchen, mixer
let loadingManager
let itemsData = {}
const clock = new THREE.Clock()

// Initialize the scene
function init() {
  // Create loading manager
  loadingManager = new THREE.LoadingManager()

  loadingManager.onProgress = (url, loaded, total) => {
    const progress = (loaded / total) * 100
    console.log(`Loading: ${Math.round(progress)}%`)
  }

  loadingManager.onLoad = () => {
    document.getElementById("loading-screen").style.display = "none"
  }

  // Create scene
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0x121212)

  // Create camera
  camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000)
  camera.position.set(0, 1.6, 5)

  // Create renderer
  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setSize(window.innerWidth, window.innerHeight)
  renderer.setPixelRatio(window.devicePixelRatio)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  document.getElementById("scene-container").appendChild(renderer.domElement)

  // Add lights
  addLights()

  // Add controls
  controls = new THREE.OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.05
  controls.minDistance = 2
  controls.maxDistance = 10
  controls.maxPolarAngle = Math.PI / 2

  // Initialize raycaster for object selection
  raycaster = new THREE.Raycaster()
  mouse = new THREE.Vector2()

  // Load 3D models
  loadKitchenScene()

  // Add event listeners
  window.addEventListener("resize", onWindowResize)
  window.addEventListener("click", onClick)
  window.addEventListener("mousemove", onMouseMove)

  // Start animation loop
  animate()
}

// Add lights to the scene
function addLights() {
  // Ambient light
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.5)
  scene.add(ambientLight)

  // Directional light (sun-like)
  const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
  directionalLight.position.set(5, 10, 7)
  directionalLight.castShadow = true

  // Adjust shadow properties
  directionalLight.shadow.mapSize.width = 1024
  directionalLight.shadow.mapSize.height = 1024
  directionalLight.shadow.camera.near = 0.5
  directionalLight.shadow.camera.far = 50
  directionalLight.shadow.camera.left = -10
  directionalLight.shadow.camera.right = 10
  directionalLight.shadow.camera.top = 10
  directionalLight.shadow.camera.bottom = -10

  scene.add(directionalLight)

  // Point lights for more realistic lighting
  const pointLight1 = new THREE.PointLight(0xffffff, 0.5)
  pointLight1.position.set(0, 3, 0)
  scene.add(pointLight1)

  const pointLight2 = new THREE.PointLight(0xffa500, 0.3)
  pointLight2.position.set(-3, 2, -3)
  scene.add(pointLight2)
}

// Load the kitchen scene and items
function loadKitchenScene() {
  // Define item data
  itemsData = {
    knife: {
      name: "Professional Chef Knife",
      description:
        "High-carbon stainless steel chef knife with ergonomic handle for precise cutting and slicing. Perfect balance and weight for professional use.",
      price: "$129.99",
      image: "assets/images/chef-knife.jpg",
      position: new THREE.Vector3(1.2, 0.9, 0.5),
      rotation: new THREE.Euler(0, Math.PI / 4, 0),
      scale: new THREE.Vector3(0.5, 0.5, 0.5),
      modelPath: "models/knife.glb",
    },
    pan: {
      name: "Non-stick Frying Pan",
      description:
        "Premium non-stick frying pan with triple-layer coating and heat-resistant handle. Even heat distribution for perfect cooking results every time.",
      price: "$79.99",
      image: "assets/images/pan.jpg",
      position: new THREE.Vector3(-1.5, 0.9, 0),
      rotation: new THREE.Euler(0, Math.PI / 6, 0),
      scale: new THREE.Vector3(0.7, 0.7, 0.7),
      modelPath: "models/pan.glb",
    },
    mixer: {
      name: "Professional Stand Mixer",
      description:
        "Powerful stand mixer with 10 speed settings and 5-quart stainless steel bowl. Includes dough hook, flat beater, and wire whip attachments.",
      price: "$349.99",
      image: "assets/images/mixer.jpg",
      position: new THREE.Vector3(0, 0.9, -1.5),
      rotation: new THREE.Euler(0, Math.PI / 2, 0),
      scale: new THREE.Vector3(0.8, 0.8, 0.8),
      modelPath: "models/mixer.glb",
    },
    apron: {
      name: "Premium Chef Apron",
      description:
        "Heavy-duty cotton apron with adjustable neck strap and large front pockets. Water and stain-resistant for professional kitchen use.",
      price: "$49.99",
      image: "assets/images/apron.jpg",
      position: new THREE.Vector3(-1, 1.5, -1),
      rotation: new THREE.Euler(0, Math.PI / 3, 0),
      scale: new THREE.Vector3(0.6, 0.6, 0.6),
      modelPath: "models/apron.glb",
    },
    oven: {
      name: "Convection Oven",
      description:
        "Professional-grade convection oven with digital controls and multiple cooking modes. Precise temperature control for perfect baking results.",
      price: "$499.99",
      image: "assets/images/oven.jpg",
      position: new THREE.Vector3(2, 1, -1.5),
      rotation: new THREE.Euler(0, -Math.PI / 4, 0),
      scale: new THREE.Vector3(0.9, 0.9, 0.9),
      modelPath: "models/oven.glb",
    },
    spatula: {
      name: "Silicone Spatula Set",
      description:
        "Heat-resistant silicone spatula set with stainless steel handles. Perfect for mixing, folding, and scraping without scratching your cookware.",
      price: "$24.99",
      image: "assets/images/spatula.jpg",
      position: new THREE.Vector3(0.8, 0.9, 0),
      rotation: new THREE.Euler(0, Math.PI / 2, Math.PI / 6),
      scale: new THREE.Vector3(0.4, 0.4, 0.4),
      modelPath: "models/spatula.glb",
    },
  }

  // Create kitchen floor and walls
  createKitchenEnvironment()

  // Load kitchen items
  const loader = new THREE.GLTFLoader(loadingManager)

  // For demonstration purposes, we'll create placeholder objects
  // In a real implementation, you would load actual GLB models
  Object.keys(itemsData).forEach((key) => {
    const item = itemsData[key]

    // Create placeholder geometry
    let geometry

    switch (key) {
      case "knife":
        geometry = new THREE.BoxGeometry(0.5, 0.05, 2)
        break
      case "pan":
        geometry = new THREE.CylinderGeometry(1, 1, 0.2, 32)
        break
      case "mixer":
        geometry = new THREE.Group()
        const base = new THREE.Mesh(
          new THREE.BoxGeometry(1, 0.5, 1),
          new THREE.MeshStandardMaterial({ color: 0xcccccc }),
        )
        const top = new THREE.Mesh(
          new THREE.SphereGeometry(0.5, 32, 16),
          new THREE.MeshStandardMaterial({ color: 0xcccccc }),
        )
        top.position.y = 0.7
        geometry.add(base)
        geometry.add(top)
        break
      case "apron":
        geometry = new THREE.PlaneGeometry(1, 1.5)
        break
      case "oven":
        geometry = new THREE.BoxGeometry(1.5, 1.2, 1)
        break
      case "spatula":
        geometry = new THREE.Group()
        const handle = new THREE.Mesh(
          new THREE.CylinderGeometry(0.05, 0.05, 1, 16),
          new THREE.MeshStandardMaterial({ color: 0x333333 }),
        )
        handle.rotation.x = Math.PI / 2
        handle.position.z = -0.5
        const head = new THREE.Mesh(
          new THREE.BoxGeometry(0.3, 0.05, 0.5),
          new THREE.MeshStandardMaterial({ color: 0xe53935 }),
        )
        geometry.add(handle)
        geometry.add(head)
        break
      default:
        geometry = new THREE.BoxGeometry(1, 1, 1)
    }

    // If geometry is not a group, create a mesh
    let mesh
    if (geometry instanceof THREE.Group) {
      mesh = geometry
    } else {
      const material = new THREE.MeshStandardMaterial({
        color: key === "apron" ? 0xe53935 : 0xcccccc,
      })
      mesh = new THREE.Mesh(geometry, material)
    }

    // Set position, rotation, and scale
    mesh.position.copy(item.position)
    mesh.rotation.copy(item.rotation)

    if (!(geometry instanceof THREE.Group)) {
      mesh.scale.copy(item.scale)
    }

    // Add to scene
    mesh.userData = { itemId: key }
    mesh.castShadow = true
    mesh.receiveShadow = true

    // Add subtle animation
    animateObject(mesh)

    scene.add(mesh)
  })
}

// Create kitchen environment (floor, walls, counters)
function createKitchenEnvironment() {
  // Floor
  const floorGeometry = new THREE.PlaneGeometry(10, 10)
  const floorMaterial = new THREE.MeshStandardMaterial({
    color: 0x333333,
    roughness: 0.8,
    metalness: 0.2,
  })
  const floor = new THREE.Mesh(floorGeometry, floorMaterial)
  floor.rotation.x = -Math.PI / 2
  floor.position.y = 0
  floor.receiveShadow = true
  scene.add(floor)

  // Walls
  const wallMaterial = new THREE.MeshStandardMaterial({
    color: 0x212121,
    roughness: 0.9,
    metalness: 0.1,
  })

  // Back wall
  const backWallGeometry = new THREE.PlaneGeometry(10, 4)
  const backWall = new THREE.Mesh(backWallGeometry, wallMaterial)
  backWall.position.z = -5
  backWall.position.y = 2
  backWall.receiveShadow = true
  scene.add(backWall)

  // Left wall
  const leftWallGeometry = new THREE.PlaneGeometry(10, 4)
  const leftWall = new THREE.Mesh(leftWallGeometry, wallMaterial)
  leftWall.position.x = -5
  leftWall.position.y = 2
  leftWall.rotation.y = Math.PI / 2
  leftWall.receiveShadow = true
  scene.add(leftWall)

  // Right wall
  const rightWallGeometry = new THREE.PlaneGeometry(10, 4)
  const rightWall = new THREE.Mesh(rightWallGeometry, wallMaterial)
  rightWall.position.x = 5
  rightWall.position.y = 2
  rightWall.rotation.y = -Math.PI / 2
  rightWall.receiveShadow = true
  scene.add(rightWall)

  // Kitchen counter
  const counterGeometry = new THREE.BoxGeometry(8, 0.1, 2)
  const counterMaterial = new THREE.MeshStandardMaterial({
    color: 0x424242,
    roughness: 0.5,
    metalness: 0.3,
  })
  const counter = new THREE.Mesh(counterGeometry, counterMaterial)
  counter.position.y = 0.8
  counter.position.z = -1
  counter.receiveShadow = true
  counter.castShadow = true
  scene.add(counter)

  // Counter base
  const baseGeometry = new THREE.BoxGeometry(8, 0.8, 1.8)
  const baseMaterial = new THREE.MeshStandardMaterial({
    color: 0x212121,
    roughness: 0.8,
    metalness: 0.2,
  })
  const base = new THREE.Mesh(baseGeometry, baseMaterial)
  base.position.y = 0.4
  base.position.z = -1
  base.receiveShadow = true
  base.castShadow = true
  scene.add(base)
}

// Add subtle animation to objects
function animateObject(object) {
  const initialY = object.position.y
  const initialRotY = object.rotation.y

  // Store animation parameters in userData
  object.userData.animation = {
    initialY: initialY,
    initialRotY: initialRotY,
    floatSpeed: 0.5 + Math.random() * 0.5,
    rotateSpeed: 0.2 + Math.random() * 0.3,
    floatAmplitude: 0.05 + Math.random() * 0.05,
    timeOffset: Math.random() * Math.PI * 2,
  }
}

// Update object animations
function updateAnimations(deltaTime) {
  scene.traverse((object) => {
    if (object.isMesh && object.userData.animation) {
      const anim = object.userData.animation
      const time = clock.elapsedTime + anim.timeOffset

      // Floating animation
      object.position.y = anim.initialY + Math.sin(time * anim.floatSpeed) * anim.floatAmplitude

      // Subtle rotation
      object.rotation.y = anim.initialRotY + Math.sin(time * anim.rotateSpeed) * 0.05
    }
  })
}

// Handle window resize
function onWindowResize() {
  camera.aspect = window.innerWidth / window.innerHeight
  camera.updateProjectionMatrix()
  renderer.setSize(window.innerWidth, window.innerHeight)
}

// Handle mouse move for cursor change
function onMouseMove(event) {
  // Calculate mouse position in normalized device coordinates
  mouse.x = (event.clientX / window.innerWidth) * 2 - 1
  mouse.y = -(event.clientY / window.innerHeight) * 2 + 1

  // Check if mouse is over an interactive object
  raycaster.setFromCamera(mouse, camera)
  const intersects = raycaster.intersectObjects(scene.children, true)

  if (intersects.length > 0) {
    const object = getInteractiveObject(intersects)

    if (object) {
      document.body.style.cursor = "pointer"
    } else {
      document.body.style.cursor = "auto"
    }
  } else {
    document.body.style.cursor = "auto"
  }
}

// Handle click events
function onClick(event) {
  // Calculate mouse position in normalized device coordinates
  mouse.x = (event.clientX / window.innerWidth) * 2 - 1
  mouse.y = -(event.clientY / window.innerHeight) * 2 + 1

  // Check if click is on an interactive object
  raycaster.setFromCamera(mouse, camera)
  const intersects = raycaster.intersectObjects(scene.children, true)

  if (intersects.length > 0) {
    const object = getInteractiveObject(intersects)

    if (object) {
      showItemDetails(object.userData.itemId)
    }
  }
}

// Get the first interactive object from intersects
function getInteractiveObject(intersects) {
  for (let i = 0; i < intersects.length; i++) {
    let object = intersects[i].object

    // Traverse up to find parent with itemId
    while (object && !object.userData.itemId) {
      object = object.parent
    }

    if (object && object.userData.itemId) {
      return object
    }
  }

  return null
}

// Show item details in modal
function showItemDetails(itemId) {
  const item = itemsData[itemId]

  if (item) {
    // Set modal content
    document.getElementById("modal-title").textContent = item.name
    document.getElementById("modal-description").textContent = item.description
    document.getElementById("modal-price").textContent = item.price
    document.getElementById("modal-image").src = item.image

    // Show modal
    const modal = document.getElementById("item-modal")
    modal.style.display = "block"

    // Add close event
    const closeBtn = document.querySelector(".close-modal")
    closeBtn.onclick = () => {
      modal.style.display = "none"
    }

    // Close when clicking outside
    window.onclick = (event) => {
      if (event.target === modal) {
        modal.style.display = "none"
      }
    }
  }
}

// Animation loop
function animate() {
  requestAnimationFrame(animate)

  // Update controls
  controls.update()

  // Update animations
  const deltaTime = clock.getDelta()
  updateAnimations(deltaTime)

  // Render scene
  renderer.render(scene, camera)
}

// Initialize the scene when the page loads
window.addEventListener("load", init)
