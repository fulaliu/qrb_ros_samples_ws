cmake_minimum_required(VERSION 3.16)

project(qrb_followme)

#
# Dependencies
#

find_package(ament_cmake REQUIRED)

#
# Install MoveIt Pro application resources
#

install(
  DIRECTORY
    config
    launch
    objectives
    waypoints
  DESTINATION share/${PROJECT_NAME}
)

# Install package-local description resources (scene, robot, people,
# MaleVisitorOnPhone, LICENSES.md). The office scene XML files and the
# shared assets come from qrb_remote_assistant_sim and are linked below.
install(
  DIRECTORY description/
  DESTINATION share/${PROJECT_NAME}/description
)

if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/README.md")
  install(
    FILES README.md
    DESTINATION share/${PROJECT_NAME}
  )
endif()

#
# Reuse simulation resources from qrb_remote_assistant_sim.
#
# Relative symbolic links keep the installed workspace relocatable.
# Supports colcon isolated install, merge install, and repeated installation.
# qrb_remote_assistant_sim must be installed first; it is declared as a
# dependency in package.xml so that colcon orders the builds accordingly.
#

install(CODE [[

  set(followme_prefix "${CMAKE_INSTALL_PREFIX}")

  get_filename_component(prefix_name "${followme_prefix}" NAME)

  if(prefix_name STREQUAL "qrb_followme")
    # Isolated install: install/qrb_followme/ and install/qrb_remote_assistant_sim/
    get_filename_component(install_root "${followme_prefix}" DIRECTORY)
    set(remote_prefix "${install_root}/qrb_remote_assistant_sim")
  else()
    # Merge install: install/share/qrb_followme/ and install/share/qrb_remote_assistant_sim/
    set(remote_prefix "${followme_prefix}")
  endif()

  set(followme_desc
    "$ENV{DESTDIR}${followme_prefix}/share/qrb_followme/description")
  set(remote_desc
    "$ENV{DESTDIR}${remote_prefix}/share/qrb_remote_assistant_sim/description")

  if(NOT EXISTS "${remote_desc}/office_walls.xml")
    message(FATAL_ERROR
      "qrb_remote_assistant_sim resources not found: ${remote_desc}")
  endif()

  function(create_resource_link source destination)
    if(NOT EXISTS "${source}")
      message(FATAL_ERROR "Shared resource does not exist: ${source}")
    endif()

    get_filename_component(destination_dir "${destination}" DIRECTORY)
    file(MAKE_DIRECTORY "${destination_dir}")
    file(RELATIVE_PATH relative_source "${destination_dir}" "${source}")

    if(IS_SYMLINK "${destination}")
      file(REMOVE "${destination}")
    elseif(EXISTS "${destination}")
      message(FATAL_ERROR
        "Cannot replace existing non-symlink resource: ${destination}")
    endif()

    file(CREATE_LINK "${relative_source}" "${destination}" SYMBOLIC RESULT result)
    if(NOT result STREQUAL "0")
      message(FATAL_ERROR
        "Failed to create resource link: ${destination}: ${result}")
    endif()

    message(STATUS "Linked ${destination} -> ${relative_source}")
  endfunction()

  # Shared office scene XML files.
  foreach(name IN ITEMS
      office_walls.xml
      office_furniture.xml
  )
    create_resource_link("${remote_desc}/${name}" "${followme_desc}/${name}")
  endforeach()

  # Shared simulation assets referenced by the office scene and the robot model.
  # MaleVisitorOnPhone is local to qrb_followme.
  foreach(name IN ITEMS
      ACE_Coffee_Mug_Kristen_16_oz_cup
      Coke
      FemaleVisitorSit
      FoodCourtTable1
      MaleVisitorSit
      MonitorAndKeyboard
      OfficeChairGrey
      Sofa
      VisitorKidSit
      WhiteCabinet
      wheelTec_AMR_mini.STL
  )
    create_resource_link(
      "${remote_desc}/assets/${name}"
      "${followme_desc}/assets/${name}")
  endforeach()

]])

ament_package()
