print("[TownTOCityAP] Potato runtime initialized!")

RegisterKeyBind(Key.F6, function()
    ExecuteInGameThread(function()
        local manager = FindFirstOf("CampaignManager")
    
        if manager and manager:IsValid() then
            print("[TTC AP] CampaignManager found!\n")
            print(manager:GetFullName() .. "\n")

            local active_manager = manager:GET()

            if active_manager and active_manager:IsValid() then
                print("[TTC AP] Active manager: " .. active_manager:GetFullName() .. "\n")
            else
                print("[TTC AP] Active manager not found.\n")
            end

            local building = StaticFindObject("/Game/GameData/Buildings/Beautification/DABuilding_PicnicclothTable.DABuilding_PicnicclothTable")

            if active_manager and active_manager:IsValid() and building and building:IsValid() then
                print("[TTC AP] Building found!\n")
                print(building:GetFullName() .. "\n")
                local state = active_manager:getBuildingUnlockState(building)
                print("[TTC AP] Building unlock state: " .. tostring(state) .. "\n")
                if state == 0 then
                    print("[TTC AP] Attempting building unlock...\n")

                    active_manager:setBuildingUnlockStateInCampaign(building, 3)

                    local new_state = active_manager:getBuildingUnlockState(building)
                    print("[TTC AP] New unlock state: " .. tostring(new_state) .. "\n")
                end
            else
                print("[TTC AP] Building not found. \n")
            end
        else
            print("[TTC AP] CampaignManager not found.\n")
        end
    end)
end)

RegisterKeyBind(Key.F7, function()
    local bridge_path = os.getenv("LOCALAPPDATA") .. "/TownTOCityAP/"
    local message_path = bridge_path .. "message.txt"

    local file = io.open(message_path, "r")

    if file then
        local message = file:read("*a")
        file:close()
    
        print("[TTC AP] Message received: " .. message .. "\n")

        local response_path = bridge_path .. "response.txt"
        local response_file = io.open(response_path, "w")

        if response_file then
            response_file:write("Potato delivery confirmed!")
            response_file:close()

            print ("[TTC AP] Response sent!\n")
        else
            print("[TTC AP] Unable to write response. \n")
        end
    else
        print("[TTC AP] No message found.\n")
    end
end)